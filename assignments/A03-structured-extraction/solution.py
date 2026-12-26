"""A03 — Structured Extraction. Fill in the TODOs.  Run:  DOMAIN=banking python solution.py"""

import json, os, re
from datetime import date
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
PACK = json.loads(
    (
        Path(__file__).parents[1]
        / "datasets"
        / f"{os.getenv('DOMAIN', 'banking')}.json"
    ).read_text()
)
EXTRACTION = PACK["extraction"]  # fields, rules, docs


from langchain.chat_models import init_chat_model

model = init_chat_model(
    os.getenv("MODEL_NAME", "openai/gpt-oss-20b"),
    model_provider=os.getenv("MODEL_PROVIDER", "groq"),
    temperature=0,
)
RULES = EXTRACTION["rules"]  # rules for masking, formats, date checks

SYSTEM = """You extract structured information from customer emails for the {domain} support team.
Pick exactly ONE value for each field:
- if you are not sure about a field, leave it blank (null) and never guess
- the email was received on {reference_date}: resolve dates like "yesterday" or "3rd Dec" against it
- write dates as YYYY-MM-DD
"""

from typing import Literal, Optional
from pydantic import create_model, Field


def build_schema():
    fields = {}

    TYPE_MAPPING = {
        "str": str,
        "float": float,
        "int": int,
        "date": str,  # TODO: validate date format
    }

    for field in EXTRACTION["fields"]:
        if field["type"] == "enum":
            field_type = Literal[tuple(field["values"])]
        elif field["type"] in TYPE_MAPPING:
            field_type = TYPE_MAPPING[field["type"]]
        else:
            raise ValueError(f"Unsupported field type: {field['type']}")

        # Always nullable: "required" is checked in apply_rules, so the model never has to guess
        fields[field["name"]] = (
            Optional[field_type],
            Field(default=None, description=field.get("description", "")),
        )

    return create_model("OutPutModel", **fields)


chain = model.with_structured_output(build_schema())


def extract(text: str, reference_date: str) -> dict:
    """Extract the pack's fields from one email; on invalid output, retry once with the error."""
    messages = [
        ("system", SYSTEM.format(domain=PACK["domain"], reference_date=reference_date)),
        ("human", text),
    ]
    for attempt in range(2):
        try:
            result = chain.invoke(messages)
            if result is None:
                raise ValueError("No structured output was returned")
            return result.model_dump()
        except Exception as e:
            # Invalid output is a ValueError (Pydantic/LangChain) or an HTTP 400 (Groq checks it too)
            invalid = isinstance(e, ValueError) or getattr(e, "status_code", None) == 400
            if attempt == 1 or not invalid:
                raise
            messages.append(("human", f"Your last answer was invalid:\n{e}\nFix it and answer again."))


def apply_rules(record: dict, reference_date: str) -> dict:
    """Enforce the pack's rules in code: bad values become None, missing required fields go in needs_info."""
    record, today = dict(record), date.fromisoformat(reference_date)

    for field in EXTRACTION["fields"]:
        name, value = field["name"], record.get(field["name"])
        if field["type"] == "date" and value is not None:
            try:
                value = date.fromisoformat(value)
            except ValueError:
                value = None

        # Field names come from the pack: a rule applies to the field it mentions
        for rule in (r for r in RULES if name in r):
            if "outside_return_window" in rule:  # None = purchase date unknown
                days = int(re.search(r"(\d+) days", rule)[1])
                record["outside_return_window"] = (today - value).days > days if value else None
            elif value is None:
                continue
            elif "must be > 0" in rule:
                value = value if value > 0 else None
            elif "exactly 4 digits" in rule:  # full card number -> keep only the last 4
                digits = re.sub(r"\D", "", value)
                value = digits[-4:] if len(digits) == 4 or len(digits) >= 13 else None
            elif "not be after reference_date" in rule:
                value = value if value <= today else None
            elif match := re.search(r"must match (\S+)<digits>", rule):
                value = value.strip().upper()
                value = value if re.fullmatch(re.escape(match[1]) + r"\d+", value) else None

        if isinstance(value, str):  # a card number must not survive in any other field either
            value = re.sub(r"\d(?:[ -]?\d){12,18}", "[REDACTED]", value)
        record[name] = value.isoformat() if isinstance(value, date) else value

    record["needs_info"] = [
        f["name"] for f in EXTRACTION["fields"] if f["required"] and record[f["name"]] is None
    ]
    return record


def evaluate() -> float:
    """TODO: compare each field with doc['expected']; print mismatches; return field-level accuracy."""

    docs = EXTRACTION["docs"]
    success_count = 0
    total_fields = 0

    for doc_number, doc in enumerate(docs, start=1):
        try:
            record = extract(doc["text"], doc["reference_date"])
            record = apply_rules(record, doc["reference_date"])
        except Exception as e:
            # Only the error type: the email text and error message can contain a full card number
            print(f"ERROR: doc {doc_number}: {type(e).__name__}")
            continue

        for field in EXTRACTION["fields"]:
            field_name = field["name"]
            expected_value = doc["expected"].get(field_name)
            actual_value = record.get(field_name)
            total_fields += 1
            if actual_value != expected_value:
                print(
                    f"FAIL: doc {doc_number}, field '{field_name}': got '{actual_value}', expected '{expected_value}'"
                )
            else:
                success_count += 1

    return success_count / total_fields if total_fields > 0 else 0


if __name__ == "__main__":
    print(f"{PACK['domain']} | field accuracy={evaluate():.0%}")

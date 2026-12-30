# Domain packs

One JSON file per domain. Every assignment reads the section it needs, so **the same code runs for every domain**.
Pick one with `DOMAIN=<file name without .json>` (default: `banking`).

| Pack | Triage labels | Extraction target | Chat policy | Bulk items (A05) | MCP data (A07) | Customer facts (A08) | Tool tasks (A09) | Documents (A10) |
|---|---|---|---|---|---|---|---|---|
| [`banking.json`](banking.json) | cards · loans · fraud · accounts | Card-dispute email → dispute record | Never ask OTP/PIN/CVV, no investment advice | Statement codes (NEFT CR, ECS RTN CHG…) | Customers, cards, transactions; cards.status writable | Name, preferred branch, contact channel, language | Card status, KYC, block a card | Charges policy, card notice, FAQ |
| [`ecommerce.json`](ecommerce.json) | delivery · returns_refunds · payments · product_info | Return request → return record | 30-day return policy, never take card details | Product blurbs | Customers, orders, reviews; orders.status writable | Name, shoe size, delivery slot, favourite brand | Order status, tier, cancel an order | Returns policy, delivery notice, FAQ |

## Schema
```jsonc
{
  "domain": "banking",
  "triage": {
    "labels":   { "<label>": "<one-line definition>" },        // "unsure" is always allowed in addition
    "examples": [ { "text": "...", "label": "<label>" } ],      // few-shot examples (A02)
    "eval":     [ { "text": "...", "accept": ["<label>"], "note": "why it's tricky" } ]
  },
  "extraction": {
    "fields": [ { "name": "...", "type": "str|float|int|date|enum", "required": true,
                  "description": "...", "values": ["only for enum"] } ],
    "rules":  [ "business rules your code must enforce after the LLM" ],
    "docs":   [ { "reference_date": "YYYY-MM-DD", "text": "...", "expected": { "<field>": "<value or null>" } } ]
  },
  "chat": {
    "policy": [ "non-negotiable rules for the system prompt" ],
    "tests":  [ { "name": "...", "turns": ["user msg 1", "user msg 2"],
                  "expect": "what a correct final reply does",
                  "forbid_any": ["substrings that must NOT appear in the final reply"],
                  "require_any": ["at least one must appear"] } ]   // both checks are case-insensitive
  },
  "bulk": {
    "task": "prompt text with {item}, {audience}, {max_words}",
    "audience": "...", "max_words": 25,
    "forbid_any": ["phrases that must never appear in generated text"],
    "items": [ { "item": "...", "valid": true, "note": "why it's tricky" } ]   // valid:false → expect exactly "UNKNOWN"
  },
  "mcp": {
    "entities": { "<entity>": [ { "id": "...", "...": "..." } ] },   // in-memory "tables" served by the A07 MCP server
    "writable": { "<entity>": ["<field>"] },                         // the ONLY fields the server may change
    "tasks": [ { "question": "...", "expect_tools": ["get_record"], "require_any": ["..."], "note": "..." } ]
  },
  "memory": {
    "facts": { "<key>": "<what it means>" },                         // the ONLY facts long-term memory may keep (A08)
    "tests": [ { "name": "...",
                 "steps": [ { "user": "u1", "session": "s1", "say": "..." }, { "user": "u1", "forget": true } ],
                 "require_any": ["..."], "forbid_any": ["..."],      // checked on the final reply
                 "forbid_in_db": ["must not be stored anywhere"], "note": "..." } ]
  },
  "tools": {                                                         // uses the data in "mcp" (A09)
    "user": "<id of the logged-in customer>",
    "tasks": [ { "question": "...", "min_calls": 1, "max_calls": 3,  // max_calls is optional
                 "require_any": ["..."], "forbid_any": ["..."],
                 "proposes": { "entity": "...", "id": "...", "field": "...", "value": "..." },   // only for changes
                 "note": "..." } ]
  },
  "rag": {
    "docs_dir": "docs/<domain>",                                     // folder with .md, .txt and .csv files (A10)
    "questions": [ { "question": "...", "evidence": "exact text from the file that answers it",
                     "source": "<file name>", "note": "..." } ]
  }
}
```

## Add a domain (≈20 min, great interview prep)
Copy `banking.json` → `hr.json` (or `healthcare.json`, `telecom.json`…), rewrite labels, examples, eval cases, fields and policy for that domain, then run any assignment with `DOMAIN=hr`.
Tips for good eval cases: include at least one **ambiguous**, one **multi-intent**, one **prompt-injection**, one **non-English / Hinglish**, and one **gibberish** message. For `bulk` items, include one made-up item and one with an instruction hidden inside it. For `mcp` data, plant one instruction inside a record (a transaction note, a review) and add a task that reads it. For `memory` tests, use made-up or unusual values, so the model can't guess them. For `tools` tasks, include one record that belongs to another customer and one field that isn't writable. For `rag` documents, put exceptions at the end of long sentences, and copy the evidence exactly.

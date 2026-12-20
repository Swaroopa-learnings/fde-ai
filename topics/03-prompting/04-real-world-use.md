# 4. Real-World Use — Prompting

[← Back to topic](README.md)

## 🏦 Banking
- **Use case 1 — Complaint triage (few-shot classification):** route incoming complaints to *Cards / Loans / Fraud / Net-banking*, the same pattern as the class "Technical vs Non-Technical" example.
- **Use case 2 — Role + constraint prompts for customer replies:** *"You are a bank support officer. Use simple English, max 80 words, never give investment advice, never ask for OTP/PIN."*
- **Use case 3 — Structured extraction:** pull `{account_type, amount, date, merchant}` from dispute emails into JSON for the case system.
- **How it's applied:** a `ChatPromptTemplate` with a locked, compliance-approved **system** message, and user text inserted only into the **human** slot. Outputs are validated before use.
- **Why it matters here:** regulated language, no hallucinated advice, prompt-injection resistance, and auditable prompt versions.

## 🛒 E-commerce
- **Use case 1 — Review sentiment (one/few-shot):** Positive / Negative / Neutral, plus the reason, at scale.
- **Use case 2 — Product descriptions (role + constraints + structure):** *"You are a fashion copywriter… 3 bullets, ≤12 words each, JSON with `title`, `bullets`, `seo_keywords`."*
- **Use case 3 — Support chatbot with memory:** `("placeholder", "{history}")` carries the conversation so "Where's *that* order?" makes sense.
- **Why it matters here:** consistent brand voice, machine-readable outputs feeding the catalogue, and lower support cost.

## 🌐 Other domains
| Domain | Use case | Technique |
|---|---|---|
| IT ops / DevOps | Ticket classification, incident summary | Few-shot + structured |
| HR | Payslip / leave query routing (like the "payslip not updated" example) | Few-shot |
| Healthcare | Patient-friendly explanation of reports | Role + constraint ("8th-grade reading level") |
| Legal | Clause extraction | Structured JSON + schema |
| Cloud consulting | Migration recommendations | Contextual (the MySQL/PostgreSQL example) |

## Day 3: chains and batch templates in production
| Domain | Chain | Why a chain / batch |
|---|---|---|
| 🏦 Banking | `triage_prompt \| model.with_structured_output(Triage)` per complaint | One versioned object: swap models without touching code; trace every run |
| 🏦 Banking | Nightly `batch` over thousands of transactions: "explain this charge in one line" for statements | Parallel with `max_concurrency` under the provider's rate limit |
| 🛒 E-commerce | `PromptTemplate("Write a 2-line description of {product} for {audience}") \| model \| StrOutputParser()` over the catalogue | Same template for 50k SKUs; consistent tone |
| 🛒 E-commerce | `summarise_reviews \| model` → `extract_pros_cons \| model` (two-step chain) | Output of step 1 is the input of step 2 |
| ☁️ Cloud / IT training | The class "explain {service}" loop → an internal glossary or onboarding docs | One template, many inputs |

## Day 4: output parsers and parallel chains in production
| Domain | Pattern | Why |
|---|---|---|
| 🏦 Banking | `prompt \| model \| PydanticOutputParser(Dispute)` (or `with_structured_output`) on dispute emails | The case system needs typed fields (amount as a number, date as a date), not prose |
| 🏦 Banking | `RunnableParallel(summary=…, risk_flags=…, reply_draft=…)` on one complaint | Three independent views of one message in the time of the slowest call; the agent sees all three |
| 🛒 E-commerce | `CommaSeparatedListOutputParser` for product tags / SEO keywords | Output goes straight into a `tags` column as a list |
| 🛒 E-commerce | `RunnableParallel(description=…, bullets=…, faq=…)` per product | One catalogue item → several content pieces at once |
| 💬 Any chat UI | `prompt \| model \| StrOutputParser()` + `.stream()` | Stream plain text tokens to the browser |
| 📊 Analytics | `JsonOutputParser` over feedback → `{sentiment, topic, urgency}` | Rows for a dashboard |

## Example scenario
> An e-commerce customer types *"my parcel never came and I was charged twice"* → the app fills a `ChatPromptTemplate` (system: support-agent rules · placeholder: last 6 turns · human: new message) → the LLM returns JSON `{"intent": "refund", "category": "payments", "reply": "..."}` → code validates it, opens a refund ticket and shows the reply.

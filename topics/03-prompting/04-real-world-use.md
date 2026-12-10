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

## Example scenario
> An e-commerce customer types *"my parcel never came and I was charged twice"* → the app fills a `ChatPromptTemplate` (system: support-agent rules · placeholder: last 6 turns · human: new message) → the LLM returns JSON `{"intent": "refund", "category": "payments", "reply": "..."}` → code validates it, opens a refund ticket and shows the reply.

# 4. Real-World Use — LangChain

[← Back to topic](README.md)

## 🏦 Banking
- **Use case:** a customer-service copilot that must stay up 24×7 and meet data rules.
- **How it's applied:**
  - Primary: an **approved** model in the bank's cloud tenancy (e.g. via Azure OpenAI / Bedrock). Fallback: a **self-hosted** open-weight model. Never an unapproved public API.
  - `init_chat_model` makes swapping vendors after a procurement or risk review a **config change**, not a rewrite.
  - `usage_metadata` feeds cost-per-department chargeback reports.
- **Why it matters here:** **vendor risk management**, uptime SLAs and auditability. Logs record which model answered each query.

## 🛒 E-commerce
- **Use case:** product Q&A and review summarisation during big sale events (traffic spikes → provider 429s).
- **How it's applied:**
  - `fast_cheap_model.with_fallbacks([backup_provider_model])` → requests don't fail when one provider throttles.
  - `.batch()` to summarise thousands of reviews in parallel overnight.
  - A/B test two models by changing only the model string.
- **Why it matters here:** **availability = revenue** during peak sales, plus cost optimisation by routing to the cheapest model that's good enough.

## 🌐 Other domains
| Domain | Use case | Notes |
|---|---|---|
| SaaS | Multi-tenant AI features where customers choose their LLM vendor | `init_chat_model(user_cfg.model, model_provider=user_cfg.provider)` |
| Internal tools | Rapid PoCs that later move from OpenAI → self-hosted | Same LangChain code, different provider |
| FDE engagements | Client mandates a specific cloud (Bedrock / Vertex / Azure) | Integration packages exist for each; your app logic doesn't change |

## Example scenario
> Black Friday: the support bot's primary (Gemini) starts returning 429s → `with_fallbacks` automatically routes to GPT, then to a Groq-hosted open model → customers keep getting answers → the dashboard shows the primary's error rate and which fallback served traffic → the on-call team raises the quota.

# 4. Real-World Use — Tool Calling

[← Back to topic](README.md)

## 🏦 Banking
- **Use case 1 — Account questions:** *"Why is my balance low?"* → `get_transactions(days=30)`. The numbers come from the core system; the model only explains them.
- **Use case 2 — EMI calculator:** `calculate_emi(principal, rate, months)`. The maths runs in code, so it's exact and can be audited.
- **Use case 3 — Block a card:** `block_card(card_id)` runs only after the customer confirms in the app.
- **Why it matters here:** a made-up balance is a serious incident. Tools make the source of each number clear, and every call can be logged.

## 🛒 E-commerce
- **Use case 1 — Order status:** *"Where's my order?"* → `get_order(order_id)` → courier API.
- **Use case 2 — Product search:** *"black shoes under ₹3,000"* → `search_products(colour="black", max_price=3000)`. The model turns words into filters.
- **Use case 3 — Returns:** `check_return_eligibility(order_id)` applies the rule in code; the model explains the decision politely.
- **Why it matters here:** price and stock change by the minute, so they can't come from the model's training data.

## 🌐 Other domains
| Domain | Read tool | Action tool (needs confirmation) |
|---|---|---|
| Travel (class: trains) | Live train status, timetable | Book or cancel a ticket |
| Weather (class) | Current conditions | — |
| Healthcare | Find free appointment slots | Book a slot |
| HR | Leave balance | Submit a leave request |
| DevOps | Read logs, check service health | Restart a service |
| Education | Look up course progress | Enrol in a course |

## Tool or no tool?
| Situation | Best choice |
|---|---|
| Live or private data | Tool |
| Exact calculation or business rule | Tool |
| Question answered in long documents | [RAG](../07-rag/README.md), often offered to the agent as a search tool |
| The same step every time | Plain code, no LLM decision |
| Writing, summarising, explaining | No tool |

## Example scenario
> A customer writes: *"My order 77001 hasn't arrived. Can I get my money back?"* The model asks for `get_order("77001")` and `check_refund_eligibility("77001")` in one response. Code first checks that this order belongs to the logged-in customer, then runs both. The results say the order is 6 days late and can be refunded. The model explains this and asks *"Shall I start the refund of ₹1,499?"* Only when the customer presses **Confirm** does the app run `create_refund`, once, with an idempotency key so a retry can't refund twice.

# 4. Real-World Use — Memory

[← Back to topic](README.md)

## 🏦 Banking
- **Use case 1 — Support chat:** the customer explains a disputed charge once; short-term memory keeps the amount, date and merchant for the whole chat.
- **Use case 2 — Handover to a person:** the bot summarises the conversation for the agent, so the customer doesn't repeat everything.
- **Use case 3 — Preferences:** language, preferred branch and contact channel saved per customer and used in every chat.
- **What not to remember:** card numbers, OTPs, PINs, and balances. A balance changes, so read it live from the core system.
- **Why it matters here:** chats are regulated data. Where they're stored, for how long and who can read them must be decided before launch.

## 🛒 E-commerce
- **Use case 1 — Shopping assistant:** *"running shoes under ₹3,000"* → *"only blue ones"* → *"size 9"*. Each message makes sense only with the earlier ones.
- **Use case 2 — Returning customer:** shoe size, favourite brands and delivery slot remembered across visits.
- **Use case 3 — Support:** past tickets as episodic memory: *"Last time the replacement arrived damaged too"*, so offer a refund first.
- **Why it matters here:** less repetition, better suggestions. But a gift purchase isn't a preference, so be careful what you infer.

## 🌐 Other domains
| Domain | Short-term (this chat) | Long-term (this user) |
|---|---|---|
| Education (class example) | Current question and explanation | Skills, goal (FDE), weak topics |
| Healthcare | Symptoms described today | Allergies, language; strict consent and access rules |
| HR | The leave request being filled in | Location, team; never health details |
| DevOps | Steps already tried in this incident | Past incidents and their fixes |
| Coding assistant | Files open, errors seen | Project conventions, preferred style |
| Travel | Dates and city being discussed | Seat and meal preference |

## Choosing where to store it
| Need | Typical choice |
|---|---|
| Demo or unit test | RAM (`InMemorySaver`) |
| Single-machine app | SQLite |
| Production, many servers | Postgres (durable) or Redis (fast, automatic expiry) |
| Find relevant old conversations by meaning | Vector database |

## Example scenario
> Monday: a customer tells the bank's bot *"I was charged ₹499 twice. Please write to me by email."* → the messages are saved under this conversation's `thread_id`, and `contact = email` is saved under the customer's `user_id`. Wednesday: they come back in the app, a **new** conversation. The bot loads the saved facts and the summary of the open dispute: *"Welcome back. Your ₹499 dispute is in review; I'll email you when it's decided."* The dispute status is read live from the case system, not from memory. Later the customer asks to delete their data, and one delete by `user_id` removes the facts and the conversations.

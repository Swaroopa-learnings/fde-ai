# 4. Real-World Use — MCP

[← Back to topic](README.md)

## 🏦 Banking
- **Use case 1 — Read-only "account servicing" server:** `get_balance`, `get_recent_transactions`, `get_card_status`, `get_emi_schedule`. One server, reused by the customer chatbot, the agent-assist tool in the call centre and an internal IDE assistant.
- **Use case 2 — Separate "actions" server with guardrails:** `block_card`, `raise_dispute`. Kept apart from the read-only server, requires an authenticated customer context, and every call needs explicit confirmation plus an audit log.
- **Use case 3 — Policy/knowledge server:** `search_policy(query)` over fee schedules and KYC rules, so answers quote the current approved policy.
- **How it's applied:** the bank's platform team owns the servers (auth, rate limits, logging, PII masking); product teams only write agents that connect to them.
- **Why it matters here:** one controlled gateway to core systems instead of every AI project writing its own integration; access control and audit in one place.

## 🛒 E-commerce
- **Use case 1 — Order server:** `get_order_status`, `track_shipment`, `list_returns`, used by the support chatbot and the WhatsApp bot alike.
- **Use case 2 — Catalogue server:** `search_products`, `get_stock(sku, pincode)`, `get_price`. A shopping assistant answers "is this in stock near me?" with live data.
- **Use case 3 — Merchant ops server:** `update_listing`, `bulk_price_change`, internal only, with approval for bulk writes.
- **Why it matters here:** many channels (web, app, chat, voice) share the same tools; adding a channel means adding a client, not re-integrating every backend.

## 🌐 Other domains
| Domain | MCP server | Example tools |
|---|---|---|
| DevOps / cloud | Infra server | `get_pod_logs`, `describe_ec2`, `get_cloudwatch_alarm` (read-only first) |
| Developer tools | GitHub / Jira server | `get_repository` (class example), `list_open_issues`, `create_ticket` |
| Travel | Travel server (class example 2) | `get_weather`, `get_train_schedule`, `convert_currency` |
| HR | Employee server (class example 3) | `get_employee`, `list_leave_balance`; inserts only via HR approval |
| Healthcare | Appointments server | `find_slots`, `book_appointment` (with confirmation) |
| Data / analytics | SQL server | `run_readonly_query` with row limits and allowed tables |

## Example scenario
> A bank customer asks the chatbot *"Why was ₹499 deducted, and can you block my card?"* → the agent (host) has two MCP servers connected: **account-read** and **card-actions** → it calls `get_recent_transactions` (read server) and explains the annual fee → for "block my card" it calls `block_card`, but the server requires a confirmation step, so the bot asks *"Block card ending 4321? Yes / No"* → on yes, the server blocks the card and writes an audit record with the customer and session IDs. The same two servers also power the call-centre assistant, with no extra integration work.

# 4. Real-World Use — RAG

[← Back to topic](README.md)

## 🏦 Banking
- **Use case 1 — Policy assistant for staff:** *"Can we waive the charge for a senior citizen?"* → the answer with the circular number and page.
- **Use case 2 — Loan documents:** find the prepayment clause in a 60-page agreement.
- **Use case 3 — Compliance:** compare a new regulation with internal policies, section by section.
- **Why it matters here:** the source must be shown for every answer, and withdrawn circulars must never be used. Dates and versions in metadata are essential.

## 🛒 E-commerce
- **Use case 1 — Product questions:** *"Is this jacket waterproof?"* answered from the specification and the manual.
- **Use case 2 — Help centre:** returns, warranty and delivery rules, one chunk per question.
- **Use case 3 — Reviews:** *"What do people say about the battery?"* → find the relevant reviews and summarise them.
- **Not RAG:** live price, stock and order status. Use a [tool](../06-tool-calling/README.md).

## 🌐 Other domains
| Domain | Documents | Sensible chunk |
|---|---|---|
| Education (class: video) | Lecture transcripts, slides | A few minutes of speech, with the timestamp |
| Healthcare | Clinical guidelines | One recommendation with its conditions |
| Legal | Contracts, judgments | One clause, with its number |
| HR | Leave and travel policy | One section, with its heading |
| DevOps | Runbooks, past incidents | One procedure, never split in the middle |
| Manufacturing | Machine manuals | One task, with the model number |

## Which approach fits?
| Need | Use |
|---|---|
| Answers from many or changing documents | RAG |
| One short document | Put it all in the prompt |
| Live values or actions | Tool calling |
| Totals, counts, averages | SQL or pandas |
| A certain style or format | Prompting, or fine-tuning |

## Example scenario
> A bank has 3,000 circulars as PDFs. Each night a job loads new files, checks that text was really extracted, splits them by section, and stores the chunks with `circular_no`, `effective_date`, `status` and `department`. An employee asks *"What is the charge for closing an account within a year?"*. The search considers only chunks that are **active** and that the employee may read. The assistant answers in two lines, *"₹500 if closed between 14 days and 12 months [Circular 118, page 3]"*, with a link to the page. When Circular 118 is replaced, its chunks are marked withdrawn the same night, and the answer changes without touching the model.
>
> <sub>Numbers are made up.</sub>

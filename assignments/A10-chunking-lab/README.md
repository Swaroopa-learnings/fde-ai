# A10 — Chunking Lab

> **Topics:** [07 RAG](../../topics/07-rag/README.md) (loading, chunking) · **Time box:** 60 min · **Domain packs:** `banking`, `ecommerce` · **No API key needed**

## Scenario
> "We put our policies into a chatbot and it keeps getting the exceptions wrong. The vendor says we need a bigger model. Before we pay for that, find out whether the right text even reaches the model, and show us numbers."

## Why it matters (interview angle)
*"How did you choose your chunk size?"* is asked in almost every RAG interview, and *"1,000, it's the default"* is the weak answer. Here you get your own numbers. You also practise the most useful RAG debugging skill: **testing retrieval without the LLM**.

## Your task
1. `load()`: read a folder with `.md`, `.txt` and `.csv` files into `Document`s, with a clean `source`.
2. `chunk()`: split with `RecursiveCharacterTextSplitter`.
3. `intact()`: is the whole evidence for a question inside **one** chunk?
4. `search()`: a simple keyword search that returns the best `K` chunks. No embeddings yet.
5. `evaluate()`: for each setting, count the chunks, `intact`, `hit`, and the average number of characters sent per question.
6. Compare the settings, pick one, and write down why. Run with `DOMAIN=ecommerce` with **no code change**.

## Constraints
- Only fill in [`solution.py`](solution.py); keep it under ~90 lines.
- No LLM and no embeddings: everything must give the same result on every run.
- No file names in the code; the folder comes from the pack.

## Done when (acceptance checks)
- [ ] 6 `Document`s are loaded for each pack (2 text files + 4 CSV rows), and every chunk still has its `source`
- [ ] A table with all 5 settings, for both packs
- [ ] At least one setting reaches 6/6 `intact` **and** 6/6 `hit`
- [ ] For one question that fails at size 100, you can show the two chunks its evidence was cut into
- [ ] You can explain your chosen setting in two sentences, using `hit` and characters sent

<details><summary><b>🔒 Gotchas this will surface (open after your first attempt)</b></summary>

- **`hit` can never be higher than `intact`.** If the evidence was cut in two, no search method and no LLM can repair it. That's the answer to the scenario.
- **A small chunk size cuts the exceptions first**, because they're at the end of long sentences.
- **Overlap may change nothing.** In a trial, 0 and 20 (or 60) gave the same scores: the splitter repeats only whole pieces that fit in the overlap. Print the chunks and look.
- **`chunk_size` counts characters**, not tokens.
- **Compare text after cleaning up spaces.** The splitter may cut at a line break, so an exact `in` check can fail for the wrong reason.
- **The biggest chunk wins on `hit`, but not for free.** Compare the characters sent, since you pay for them on every question. With these short files a large chunk is nearly the whole section.
- **Keyword search misses other words.** *"First day"* against *"first 24 hours"* works here only because other words match. That's the reason for embeddings.
- **Common words** ("the", "is", "my") match everything, so leave them out of the score.
- **Six questions are a small test.** One question is 17 points. Say so when you present the numbers.
- Open the files with `encoding="utf-8"`; ₹ can break on Windows otherwise.
</details>

## Interview questions this prepares you for
- How do you choose chunk size and overlap?
- A RAG bot gives wrong answers. How do you find out which step is broken?
- How do you evaluate retrieval without an LLM?
- What is lost when a rule and its exception are in different chunks?

## Stretch (optional)
- Set `K = 1` and see which settings still work.
- Split the `.md` files with `MarkdownHeaderTextSplitter` and put the heading into the metadata.
- Replace the keyword search with embeddings and compare `hit`. Then write 3 questions that only one of the two finds.
- Send the best chunks to an LLM with "answer only from this text and name the source".

## My results
| Domain | Size / overlap | Chunks | Intact | Hit (K=3) | Characters per question |
|---|---|---|---|---|---|
| banking | 100 / 0 | | /6 | /6 | |
| banking | 300 / 60 | | /6 | /6 | |
| banking | 800 / 120 | | /6 | /6 | |
| ecommerce | 300 / 60 | | /6 | /6 | |

**My choice and why:**

**What I learned (3 lines):**
1.
2.
3.

# 5. Interview Guide — RAG

[← Back to topic](README.md)

## 30-second pitch
> "RAG lets an LLM answer from our own documents. Offline, I load the files, clean them, split them into chunks with metadata, embed them and store them. When a question comes in, I retrieve the most relevant chunks, filtered by the user's access rights, and ask the model to answer only from them, with citations, or say it doesn't know. Most quality problems come from loading, chunking and retrieval rather than from the model, so I measure retrieval separately from the answer."

## Basic
<details><summary><b>Q1.</b> What is RAG and why use it?</summary>

**A:** Retrieval-Augmented Generation: find relevant text first, then generate the answer from it. It gives the model private and current information without retraining, and makes citations possible.
</details>

<details><summary><b>Q2.</b> What is a LangChain <code>Document</code>?</summary>

**A:** The standard object that loaders return: `page_content` holds the text and `metadata` holds information about it, such as source and page. Because every loader returns it, the later steps are the same for all file types.
</details>

<details><summary><b>Q3.</b> Why do we chunk documents?</summary>

**A:** A small piece about one subject matches a question better than a whole file, costs less to send, and fits the limits of the embedding model and the context window.
</details>

<details><summary><b>Q4.</b> What is chunk overlap for?</summary>

**A:** It repeats some text between neighbouring chunks, so a sentence near a boundary keeps its context. Around 10–20% is a common start. Too much wastes storage and returns near-duplicates.
</details>

## Intermediate
<details><summary><b>Q5.</b> <code>CharacterTextSplitter</code> vs <code>RecursiveCharacterTextSplitter</code>?</summary>

**A:** The first splits on one separator, and a piece without it can be larger than `chunk_size`. The recursive one tries paragraphs, lines, words and finally characters, so it stays within the limit and keeps related text together where it can. I use the recursive one by default.
</details>

<details><summary><b>Q6.</b> How do you choose the chunk size?</summary>

**A:** I start at about 500–1,000 characters with 10–20% overlap, look at the chunks, and then test a few settings on 30–50 real questions: is the right chunk in the top k? Document structure matters more than the exact number, so for policies I split by heading.
</details>

<details><summary><b>Q7.</b> RAG or fine-tuning?</summary>

**A:** RAG for knowledge, especially when it changes or needs citations. Fine-tuning for behaviour: style, format, a narrow task. They can be combined.
</details>

<details><summary><b>Q8.</b> Models have huge context windows. Why still use RAG?</summary>

**A:** For one short document I wouldn't. For thousands of documents it doesn't fit, you pay for every token on every question, it's slower, and details in the middle of long contexts can be missed. You also need retrieval to apply access rights.
</details>

## Advanced / Scenario-based
<details><summary><b>Q9.</b> The RAG bot gives wrong answers. How do you debug it?</summary>

**A:** Follow the pipeline. Is the answer in the loaded text? Is it whole in one chunk? Was that chunk retrieved? Was it in the prompt? Only then look at the prompt and the model. The first step that fails is the one to fix, and it's often parsing or chunking.
</details>

<details><summary><b>Q10.</b> The answer gives the rule but misses the exception. Why?</summary>

**A:** The exception is probably in the next chunk. Options: split by section, larger chunks, more overlap, or retrieve small chunks but send the whole parent section to the model.
</details>

<details><summary><b>Q11.</b> How do you stop employees seeing documents they shouldn't?</summary>

**A:** Copy the access rights from the source system into each chunk's metadata, and filter in the search using the logged-in user's groups. Telling the LLM to keep it secret isn't a control. I test it with two users and the same question, and update rights when they change in the source.
</details>

<details><summary><b>Q12.</b> How do you handle documents that change?</summary>

**A:** Give each document a stable ID and a content hash. If the hash changes, delete the old chunks and index the new version; if the file disappears, delete its chunks. Keep the effective date in metadata so only valid versions are searched.
</details>

<details><summary><b>Q13.</b> How do you evaluate RAG?</summary>

**A:** In two parts. Retrieval: is the correct chunk in the top k? Answer: is it supported by the retrieved text, does it answer the question, and does it say "I don't know" when it should? I keep a fixed question set, including questions with no answer, and run it after every change.
</details>

<details><summary><b>Q14.</b> The PDFs contain scans and tables. What changes?</summary>

**A:** A basic loader returns nothing for scans and jumbled numbers for tables. I detect pages with almost no text and send them to OCR, use a layout-aware parser for tables, and keep the headers with each row. I check a sample by eye before indexing thousands.
</details>

## Follow-ups to expect
- "Keyword search or vector search?" → Vectors find the same meaning in other words; keywords find exact codes and names. Many systems combine both (hybrid search).
- "RAG vs memory?" → Same mechanism; RAG uses shared documents, memory uses this user's own history.
- "Does RAG stop hallucinations?" → It reduces them. The model can still misread the text or fill gaps.

## Red flags to avoid saying
- "RAG trains the model on our documents."
- "We use 1,000 because that's the default."
- "We tell the model not to show confidential documents."

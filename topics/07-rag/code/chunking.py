"""
07 RAG: chunking

Plain-Python copy of the class notebook (snapshot 56f1278, 2026-12-29).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %% [markdown]
# ## chunking
# ### chunking is process of dividing large document or text into samllerr pieces is called chunking 
#
# ### Benifits of chunking
#
# #### faster retirvel 
# #### reducue token consumption
# #### Manage contect window
# #### Improve retrivel process

# %% [markdown]
# ## 1. CharacterTextSplitter method

# %%

from langchain_text_splitters import CharacterTextSplitter

text = """
python is a programming language.
Language is versatile and widely used.
RAG stands for Retrieval-Augmented Generation.
chunking is the process of breaking text into smaller pieces.
"""

splitter = CharacterTextSplitter(
    separator="\n",
    chunk_size=100,  # target chunk size (tokens)
    chunk_overlap=30,  # overlap (tokens)
)
chunks = splitter.split_text(text)

for i, chunk in enumerate(chunks):

    print(f"\nChunk {i+1}:")
    print(chunk)

#note if increase chunk size more text can fit into single chunk and fewer chunks will be created
# which result number of chunks will be reduced and each chunk will contain more content.

# %%
#example of enumerating students
students = ["Alice", "Bharlie", "Bob", "Charlie", "David"]
for index, student in enumerate(students):
    print(f"Student {index+1}: {student}")

# %% [markdown]
# ## RecursiveCharacterTextSplitter

# %%

from langchain_text_splitters import RecursiveCharacterTextSplitter

text = """
python is a programming language.
Language is versatile and widely used.
RAG stands for Retrieval-Augmented Generation.
chunking is the process of breaking text into smaller pieces.
"""

splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,  # target chunk size (tokens)
    chunk_overlap=30,  # overlap (tokens)
)
chunks = splitter.split_text(text)

for i, chunk in enumerate(chunks):

    print(f"\nChunk {i+1}:")
    print(chunk)

# Tries a prioritized list of separators (["\n\n", "\n", " ", ""]) in order until chunks fit chunk_size.
# Keeps paragraphs, sentences, and words intact whenever possible.

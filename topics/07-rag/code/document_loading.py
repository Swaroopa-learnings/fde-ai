"""
07 RAG: document loaders

Plain-Python copy of the class notebook (snapshot 56f1278, 2026-12-29).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %% [markdown]
# ## Document loader
# Document loader is component and its reads the data from external files PDF, Word, CSV and JSON etc...
# ### Langchain Document  which contains two components 
# ### 1.metadata data about data file name, page numner,source etc... 
# ### 2.page_content  Actual data extraction 
#
# ## Note metadata and page_content are standard lancgchain attributes

# %% [markdown]
# ## 1.PDF source

# %%
# %pip install langchain-document-loaders    # notebook magic; run in a terminal without the %

# %%
# %pip install langchain-community    # notebook magic; run in a terminal without the %

# %%
from langchain_community.document_loaders import PyPDFLoader
loader = PyPDFLoader("data/veera.pdf")
documents = loader.load()
# print(documents)
# print(len(documents))
#print(documents[0].metadata) #document metadata (overall info)
print(documents[0].page_content) #document content

# %%
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
loader = PyPDFLoader("data/veera.pdf")
documents = loader.load()
splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,  # target chunk size (tokens)
    chunk_overlap=20,  # overlap (tokens)
)
chunks = splitter.split_documents(documents)

for doc in documents:
    #print(doc.page_content)
    print(doc.metadata)
    print(doc.page_content)

# %%
for doc in documents:
    #print(doc.page_content)
    print(doc.metadata["page"] + 1)
    print(doc.metadata)
    print("----------")

# %% [markdown]
# ## Text loader

# %%
from langchain_community.document_loaders import TextLoader
loader = TextLoader("data/python.txt")
documents = loader.load()
print(documents[0].page_content)
print(documents[0].metadata)
print("----------")
# for doc in documents:
#     print(doc.page_content)
#     print(doc.metadata)
#     print("----------")

# %% [markdown]
# ## CSV Document Loader

# %%
from langchain_community.document_loaders import CSVLoader
loader = CSVLoader("data/orders.csv")
documents = loader.load()
for doc in documents:
    print(doc.page_content)
    print(doc.metadata)
    print("----------")
print("Total documents loaded:", len(documents))

# %% [markdown]
# ## Json loader

# %%
from langchain_community.document_loaders import JSONLoader

loader = JSONLoader(
    file_path="data/students.json",
    jq_schema=".[]",
    text_content=False,  # Default is True when jq_schema returns strings
)

docs = loader.load()

for doc in docs:
    print(doc.page_content)
    print(doc.metadata)

# %% [markdown]
# ## Word Doc

# %%
from langchain_community.document_loaders import Docx2txtLoader

loader = Docx2txtLoader("data/Project-Content.docx")
docs = loader.load()

for doc in docs:
    print(doc.page_content)
    print(doc.metadata)
print("Total documents loaded:", len(docs))

# %% [markdown]
# ## Print multiple doxs

# %%
from langchain_community.document_loaders import DirectoryLoader
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import Docx2txtLoader

loaders = {
    ".pdf": PyPDFLoader,
    ".txt": TextLoader,
    ".docx": Docx2txtLoader
}

all_documents = [] #We are creating an empty list to store the extracted content from all files.

for extension, loader_class in loaders.items(): # iterate over each file extension and its corresponding loader class

    loader = DirectoryLoader(
        "data/", # specify the directory containing the documents
        glob=f"**/*{extension}", # match all files with the current extension
        loader_cls=loader_class # use the corresponding loader class for the file type
    )

    all_documents.extend(loader.load()) # load the documents and add them to the list

print("Total Documents:", len(all_documents))

# %% [markdown]
# ## Print all docs content

# %%
for i, doc in enumerate(all_documents):

    print(f"\nDocument Number: {i+1}")

    print("Source:", doc.metadata.get("source"))

    print("Content:")
    print(doc.page_content)

    print("-" * 80) # print a separator line for better readability

# %% [markdown]
# ## Youtube Extraction

# %%
from langchain_community.document_loaders import YoutubeLoader

video_url = "https://www.youtube.com/watch?v=EXFKyVGnBmU"

loader = YoutubeLoader.from_youtube_url(
    video_url,
    add_video_info=True
)

documents = loader.load()

video_content = documents[0].page_content[:10000]

print("Video Transcript:")
print(video_content)

print("\nMetadata:")
print(documents[0].metadata)

# %% [markdown]
# ### Load LLM

# %%
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
llm = init_chat_model(
    "openai/gpt-oss-20b",
    model_provider="groq",
    temperature=0
)

# %% [markdown]
# ##### Question #######

# %%
question = "Explain the main concepts covered in this video."

prompt = f"""
You are a helpful video assistant.

VIDEO TRANSCRIPT:
{video_content}

QUESTION:
{question}

Explain in simple English.
"""

response = llm.invoke(prompt)

print(response.content)

# %%
while True:

    question = input("\nAsk about the video (type exit to stop): ")

    if question.lower() == "exit":
        break

    prompt = f"""
    You are a video assistant.

    Answer questions ONLY using the following video transcript.

    If the answer is not available in the transcript,
    clearly say: "This information is not available in the video."

    VIDEO TRANSCRIPT:
    {video_content}

    QUESTION:
    {question}

    Give a clear and accurate answer.
    """

    response = llm.invoke(prompt)

    print("\nAnswer:")
    print(response.content)

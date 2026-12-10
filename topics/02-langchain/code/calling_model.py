"""
LangChain — init_chat_model, invoke, multi-provider fallbacks

Plain-Python copy of the class notebook (snapshot 2026-12-09, commit bea2286).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %% [markdown]
# ## LangChain ###
# ### LC is open source fram work used to develope Generative AI applications by connecting LLM models
# ### LC helps to intercat API's and DB's etc.. Prompting and memory concepts

# %% [markdown]
# ### init_chat_model ##
# #### by usbing init_chat_model()  is function used to intialise diffferent LLM models using common method
# #### instaed of using different SDK'd we can simply use this framework to call maultipl LLM models

# %% [markdown]
# ## Basic syntax ##
# from langchain.chat_models import init_chat_model
# model = init_chat_model(
#     "model-name"
#     "model-provider" = "provdername"
#     }
#     response = model.invoke("what is aws")
#     print(response)

# %%
### Installations ###
# %pip install langchain    # notebook magic; run in a terminal without the %
# %pip install langchain-google-genai     # notebook magic; run in a terminal without the %
# %pip install langchain-openai    # notebook magic; run in a terminal without the %
# %pip install langchain-groq    # notebook magic; run in a terminal without the %

# %%
from dotenv import load_dotenv
load_dotenv()

# %%
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv() #load environment variables from .env file
model = init_chat_model (
    "gemini-3.5-flash",
    model_provider="google-genai"
)
response = model.invoke("what is aws in two lines?")
print(response) #print the entire response object
print(response.content[0]["text"]) #print the text content of the response
print(response.content[0]["type"]) #print the type of the response content
#init_chat_model() = Initializes an AI chat model.
#model.invoke() = Send input to the LLM and get the generated response.
#Note LangChain automatically reads the API key from environment variables through the provider integration.

# %%
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv() #load environment variables from .env file
model = init_chat_model (
    "qwen/qwen3.8-27b",
    model_provider="groq"
)
response = model.invoke("what is aws in two lines?")
#print(response) #print the entire response object
print(response.content) #print the content of the response

# %%
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv() #load environment variables from .env file
model = init_chat_model (
    "openai/gpt-oss-20b",
    model_provider="groq"
)
response = model.invoke("what is aws in two lines?")
#print(response) #print the entire response object
print(response.content) #print the content of the response

# %%
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv() #load environment variables from .env file
model = init_chat_model (
    "gpt-5.5",
    model_provider="openai"
)
response = model.invoke("what is aws in two lines?")
print(response) #print the entire response object

# %%
# %pip install langchain-google-genai    # notebook magic; run in a terminal without the %

# %%
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv() #load environment variables from .env file
#primary model#
gemini = init_chat_model (
    "gemini-3.5-flash",
    model_provider="google-genai"
)
#secondary model#
openai = init_chat_model (
    "gpt-5.5",
    model_provider="openai"
)

#tertiary model#
groq = init_chat_model (
    "qwen/qwen3.8-27b",
    model_provider="groq"
)

#configuration for the model#
model= gemini.with_fallbacks([openai, groq])
try:
    response = model.invoke("What is Python in 2 lines?")
    print(response.content[0]["text"])
except Exception as e:
    print(f"Error occurred: {e}")

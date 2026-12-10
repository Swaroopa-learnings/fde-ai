"""
Prompting Day 2 — ChatPromptTemplate, roles, MessagesPlaceholder

Plain-Python copy of the class notebook (snapshot 2026-12-10, commit 9e51c59).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %% [markdown]
# ## langchain- ChatPromptTemplates
# System : Define the AI behaviour 
# Human  : Previous user message 
# AI     : previous AI Reponse 
# Human  : New user question

# %%
### Using SDK without ChatPromptTemplate###
from groq import Groq
import os
from dotenv import load_dotenv
load_dotenv()
client = Groq(api_key = os.getenv("GROQ_API_KEY")
)

chat_completion = client.chat.completions.create(
    messages=[
       
        {
            "role": "user",
            "content": "Explain the importance of fast language models in two lines",
        }
    ],

    # The language model which will generate the completion.
    model="openai/gpt-oss-20b"
)

# Print the completion returned by the LLM.
print(chat_completion.choices[0].message.content)

# %%
## init chat model using langchain##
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

# %% [markdown]
# ### Langchain ChatPromptTemplate Examples

# %%
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv() #load environment variables from .env file
model = init_chat_model (
    "openai/gpt-oss-20b",
    model_provider="groq"
)

# %%
from langchain_core.prompts import ChatPromptTemplate

template = ChatPromptTemplate(
    [
        ("system", "You are a helpful AI bot. Your name is {name}."),
        ("human", "Hello, how are you doing?"),
        ("ai", "I'm doing well, thanks!"),
        ("human", "{user_input}"),
    ]
)

prompt_value = template.invoke(
    {
        "name": "Bob",
        "user_input": "What is your name?",
    }
)

response=model.invoke(prompt_value)
print(response.content)

# Output:
# ChatPromptValue(
#    messages=[
#        SystemMessage(content='You are a helpful AI bot. Your name is Bob.'),
#        HumanMessage(content='Hello, how are you doing?'),
#        AIMessage(content="I'm doing well, thanks!"),
#        HumanMessage(content='What is your name?')
#    ]
# )

# %%
### Messages Placeholder examples ###
# In addition to Human/AI/Tool/Function messages,
# you can initialize the template with a MessagesPlaceholder
# either using the class directly or with the shorthand tuple syntax:

template = ChatPromptTemplate(
    [
        ("system", "You are a helpful AI bot."),
        # Means the template will receive an optional list of messages under
        # the "conversation" key
        ("placeholder", "{conversation}"),
        # Equivalently:
        # MessagesPlaceholder(variable_name="conversation", optional=True)
    ]
)

prompt_value = template.invoke(
    {
        "conversation": [
            ("human", "Hi!"),
            ("ai", "How can I assist you today?"),
            ("human", "Can you make me an ice cream sundae?"),
            ("ai", "No."),
        ]
    }
)

# Output:
# ChatPromptValue(
#    messages=[
#        SystemMessage(content='You are a helpful AI bot.'),
#        HumanMessage(content='Hi!'),
#        AIMessage(content='How can I assist you today?'),
#        HumanMessage(content='Can you make me an ice cream sundae?'),
#        AIMessage(content='No.'),
#    ]
# )

response=model.invoke(prompt_value)
print(response.content)

# %%
## Single Variable PromptTemplate example ##
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv() #load environment variables from .env file
model = init_chat_model (
    "openai/gpt-oss-20b",
    model_provider="groq"
)

template = ChatPromptTemplate(
    [
        ("system", "You are a helpful AI bot. Your name is Carl."),
        ("human", "{user_input}"),
    ]
)



prompt_value = template.invoke("Hello, there!")
#print(prompt_value)
      
##### AI Response#### #

response=model.invoke(prompt_value)

print(response.content)

# Equivalent to
# prompt_value = template.invoke({"user_input": "Hello, there!"})

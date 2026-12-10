"""
Prompting Day 3 — Chains, the pipe operator, PromptTemplate

Plain-Python copy of the class notebook (snapshot 2026-12-10, commit 9e51c59).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %% [markdown]
# ## What is "chain" in LangChain
# ### sequence of process connect together 
# ## Pipe operator
# #### PIpe operator connect one companent to another component   |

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



#prompt_value = template.invoke("Hello, there!")
#print(prompt_value)
chain=template|model
##### AI Response#### #

response=chain.invoke("hello, there")
#response=model.invoke(prompt_value)
print(response.content)

# Equivalent to
# prompt_value = template.invoke({"user_input": "Hello, there!"})

# %% [markdown]
# ### Prompt templates ##
# Reusable text prompt
#
# ### chain prompt templates ###
# Reusable text promt with System , human , AI

# %%
from langchain_core.prompts import PromptTemplate

# Instantiation using from_template (recommended)
prompt = PromptTemplate.from_template("explain {topic} in brief")
prompt.format(topic="aws")
final = prompt.format(topic="aws") #store into final 

response=model.invoke(final)
print(response.content)

# %%
from langchain_core.prompts import PromptTemplate

prompt = PromptTemplate.from_template(
    """
    You are an experienced {role}.

    Explain {topic} for a {level} student.
    Give one real-world example.
    """
)

final_prompt = prompt.format(
    role="AWS Trainer",
    topic="Amazon rds",
    level="beginner"
)

response = model.invoke(final_prompt)

print(response.content)

# %%
from langchain_core.prompts import PromptTemplate
## Single Variable PromptTemplate example ##
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv() #load environment variables from .env file
llm = init_chat_model (
    "openai/gpt-oss-20b",
    model_provider="groq"
)

prompt = PromptTemplate.from_template(
    "Explain {service} and its real-world use case in two lines."
)

services = ["s3", "ec2", "lambda", "vpc", "subne"]

for service in services:

    final_prompt = prompt.format(service=service)

    response = llm.invoke(final_prompt)

    print(f"\nService: {service}")
    print(response.content)

"""
LLM Calling — raw HTTP, SDKs (OpenAI/Groq/Gemini), Ollama, Hugging Face, sampling params

Plain-Python copy of the class notebook (snapshot 2026-12-09, commit bea2286).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %% [markdown]
# ## LLM model calling using SDK (software development kit)
# ### SDK provides ready made libraries, inbuilt, tool to develop communication with LLM models

# %% [markdown]
# ## Without SDK 
# ### Create HTTP request 
# ### APi authentication header 
# ### preare JSON request data 
# ### Sedn the request 
# ### handles reposne and errors

# %%
# %pip install python-dotenv    # notebook magic; run in a terminal without the %

# %%
#without sdk example 
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GROQ_API_KEY")

url = "https://api.groq.com/openai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

data = {
    "model": "openai/gpt-oss-120b",
    "messages": [
        {"role": "user", "content": "What is Aws in two lines?"}
    ]
}

response = requests.post(
    url,
    headers=headers,
    json=data
)

result = response.json()

print(result["choices"][0]["message"]["content"])

# %% [markdown]
# # Open Weight Model ##

# %% [markdown]
# ## With SDK Groq with openai SDK

# %%
# %pip install openai    # notebook magic; run in a terminal without the %

# %%
### Open Weight model with groq##
from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv()
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

response = client.responses.create(
    input="Imagine you are launching a new AI company. Suggest 5 unique company names and explain each name in one sentence.",
    model="openai/gpt-oss-20b",
    temperature=0.5
)
print(response.output_text)

#request connect through OpenAI SDK to this model openai/gpt-oss-20b which hosted on groq environment  so explicitily we have to mentioned groq address url

# %% [markdown]
# ## Groq with groq SDK

# %%
# %pip install groq    # notebook magic; run in a terminal without the %

# %%
from groq import Groq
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

# %% [markdown]
# ## Open Weight Model with Gemini example ##

# %%
## Open weight model with google gemini sdk ##
from google import genai
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GEMINI_API_KEY")

# Create client
client = genai.Client(api_key=api_key)

# Call Gemma model
response = client.models.generate_content(
    model="gemma-4-26b-a4b-it",
    contents="Explain Generative AI in two lines"
)

print(response.text)

# %% [markdown]
# ## Task : try to call Open weight model using different providers except groq

# %% [markdown]
# # Closed Wight Model #

# %%
# %pip install --upgrade google-genai python-dotenv    # notebook magic; run in a terminal without the %

# %%
from google import genai
from dotenv import load_dotenv
import os

load_dotenv() #	Loads data from .env into the environment

# Get API key
api_key = os.getenv("GEMINI_API_KEY") #Reads the value of that environment variable

# Create Gemini client
client = genai.Client(api_key=api_key) #	Uses the retrieved API key

# Send request
interaction = client.interactions.create(
    model="gemini-3.5-flash", #not a open weight model but google gemini model
    input="Explain how AI works in a few words"
)

# Display response
print(interaction.output_text)

# %%
models = client.models.list()
for model in models:
    print(model.name)

# %% [markdown]
# Open-weight: More control over model deployment and customization.
#
# Closed-weight: More convenience through managed AI services.
#
# | Feature | Open-Weight Models | Closed-Weight Models |
# |---|---|---|
# | Meaning | Model weights are publicly available | Model weights are not publicly available |
# | Source code | May or may not be available | Generally not available |
# | Model download | Usually possible | Not possible |
# | Local deployment | Yes, subject to hardware and license | Generally no |
# | Cloud deployment | Yes | Yes, through provider APIs |
# | Customization | More flexibility; fine-tuning may be possible | Limited to provider-supported options |
# | Data control | More control with self-hosting | Depends on provider's data policies |
# | Infrastructure | You manage it when self-hosting | Provider manages it |
# | GPU requirement | Required for self-hosting, depending on model | Provider manages GPUs |
# | Maintenance | Your responsibility when self-hosting | Provider responsibility |
# | Scaling | You manage scaling when self-hosting | Provider manages infrastructure |
# | Pricing | Hardware, hosting and maintenance costs | API usage or subscription costs |
# | Offline usage | Possible when locally deployed | Generally requires internet |
# | Licensing | Depends on individual model license | Provider's terms and conditions |

# %% [markdown]
# ## Ollama
# #### Ollama is an open-source tool that allows you to download and run Large Language Models (LLMs) locally on your computer or server.
# Installation Process
#
# Download Ollama from the official website: https://ollama.com/download
#
# Run the installer.
#
# Complete the installation.
#
# Open Ollama.
#
# Select "No thanks, I'll use Ollama locally" if you want to use local models without account features.
#
# Execution Process
#
# Open PowerShell or Command Prompt and follow these steps.
#
# *Step 1: Verify Ollama installation
#
# ollama --version
#
# This command displays the installed Ollama version.
#
# *Step 2: Download an LLM model
#
# ollama pull qwen2.5:0.5b
#
# This command downloads the Qwen 2.5 (0.5B) model to your local machine.
#
# *Step 3: Run the downloaded model
#
# ollama run qwen2.5:0.5b
#
# This command loads the model and starts an interactive chat session.
#
# *Step 4: Ask questions directly
#
# Once the model starts, you can directly enter questions in the terminal.
#
# For example:
#
# What is Python?
#
# Explain Python functions with examples.
#
# What is AWS?
#
# Ollama generates responses using the locally downloaded model.
#
# Important Note
#
# Once the model is downloaded, you can use it for local inference without depending on external LLM APIs or an internet connection.
# | Command | Purpose |
# |---|---|
# | `ollama list` | List downloaded models |
# | `ollama pull gemma3` | Download a model |
# | `ollama run gemma3` | Run a model |
# | `ollama ps` | Show running models |
# | `ollama stop gemma3` | Stop a model |
# | `ollama rm gemma3` | Delete a model |

# %% [markdown]
# ### Below Example Calling local Ollam LLM model with SDK

# %%
# %pip install ollama    # notebook magic; run in a terminal without the %

# %%
# %ollama run gemma3 #to run the gemma3 model using ollama sdk    # notebook magic; run in a terminal without the %

# %%
import ollama

response = ollama.chat(
    model="qwen2.5:0.5b",
    messages=[
        {
            "role": "user",
            "content": "Explain Python functions with examples."
        }
    ]
)

print(response.message.content)

# %%
import ollama

response = ollama.chat(
    model="qwen2.5:0.5b",
    messages=[
        {
            "role": "user",
            "content": "Explain cloud computing. " * 100000
        }
    ]
)

print(response.message.content)

# %% [markdown]
# ## Hugging Face ##
# ### Hugging Face provide free pre-trained AI models We cna eaisly download and run locally also acesss cloud inference serveice

# %%
#This code uses Hugging Face Transformers to load and run a Qwen LLM locally and generate a response to a user prompt.
# transformers is a Hugging Face library.
# pipeline is a high-level API that simplifies working with machine learning models.
# instead of manually loading the tokenizer and model, we can use pipeline()
#example
# pipe = pipeline(
#     "text-generation",
#     model="Qwen/Qwen2.5-0.5B-Instruct",
#     device_map="auto"
# )

# %%
#Example-1
from transformers import pipeline

pipe = pipeline(
    "text-generation",
    model="Qwen/Qwen2.5-0.5B-Instruct",
    device_map="auto"
)

messages = [
    {
        "role": "user",
        "content": "Explain Python functions with examples."
    }
]

output = pipe(
    messages,
    max_new_tokens=200,
    do_sample=True,
    temperature=0.7
)

print(output[0]["generated_text"][-1]["content"])

# %% [markdown]
# | Feature | Ollama | Hugging Face | Groq |
# |---|---|---|---|
# | Main purpose | Run LLMs locally | Model ecosystem and libraries | Cloud LLM inference |
# | Model hosting | Local | Cloud or local | Cloud |
# | API available | Yes | Yes | Yes |
# | Internet required | Not for local inference | Depends on usage | Yes |
# | GPU | Optional, but useful | Depends on deployment | Provider manages it |
# | Infrastructure | Your machine/server | Your choice or hosted | Provider manages it |

# %%
import ollama

response = ollama.chat(
    model="qwen2.5:0.5b",
    messages=[
        {
            "role": "user",
           "content": "Complete this sentence: A bird sat on a"
        }
    ],
    options={
        "temperature": 0.3,
        "top_k": 50,
        "top_p": 0.8,
        "num_predict": 200
    }
)

print(response["message"]["content"])

# %%
import ollama

response = ollama.chat(
    model="qwen2.5:0.5b",
    messages=[
        {"role": "user", "content": "Explain cloud computing"}
    ],
    options={
        "num_predict": 200
    }
)

print("Response:", response.message.content)
print("Input tokens:", response.prompt_eval_count)
print("Output tokens:", response.eval_count)

# %%
import ollama

response = ollama.chat(
    model="qwen2.5:0.5b",

    messages=[
        {
            "role": "user",
            "content": "Explain cloud computing in simple words."
        }
    ],

    options={
        # Sampling Parameters
       "temperature": 0.5,  # Controls response randomness
        "top_p": 0.9,        # Controls nucleus sampling
        "top_k": 20,         # Considers top 40 probable tokens

        # Token Parameters
        #"num_ctx": 200,     # Maximum context window
        "num_predict": 500  # Maximum generated output tokens
    }
)

# Display Response
print("\nResponse:")
print(response.message.content)

# Display Token Usage
print("\nToken Usage:")
print("Input tokens:", response.prompt_eval_count)
print("Output tokens:", response.eval_count)
print("Total tokens:", response.prompt_eval_count + response.eval_count)

# %%
import ollama

temperatures = [0.1, 0.5, 1.0]

for temp in temperatures:

    response = ollama.chat(
        model="qwen2.5:0.5b",
        messages=[
            {
                "role": "user",
                "content": "Explain cloud computing in simple words."
            }
        ],
        options={
            "temperature": temp,
            "top_p": 1,
            "top_k": 2,
            "num_predict": 2000
        }
    )

    print("\nTemperature:", temp)
    print(response.message.content)

    print("Input tokens:", response.prompt_eval_count)
    print("Output tokens:", response.eval_count)

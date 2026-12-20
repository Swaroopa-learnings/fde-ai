# 2. Code — Prompting

[← Back to topic](README.md)

**Code (self-contained, in this repo):**
- Day 1: [`day_1_fundamentals_prompting.py`](code/day_1_fundamentals_prompting.py) · [`.ipynb`](code/day-1-fundamentals-prompting.ipynb)
- Day 2: [`day_2_chat_prompt_templates.py`](code/day_2_chat_prompt_templates.py) · [`.ipynb`](code/day-2-chat-prompt-templates.ipynb)
- Day 3: [`day_3_chain_operator_prompt_templates.py`](code/day_3_chain_operator_prompt_templates.py) · [`.ipynb`](code/day-3-chain-operator-prompt-templates.ipynb)
- Day 4: [`day_4_lcel_output_parsers.py`](code/day_4_lcel_output_parsers.py) · [`.ipynb`](code/day-4-lcel-output-parsers.ipynb)
- [`requirements.txt`](code/requirements.txt)

<sub>Original: [GEN-AI › Prompting](https://github.com/CloudTechDevOps/GEN-AI/tree/main/Prompting) @ `a157973`, reference only (may become private).</sub>

## Common setup (all days)
```bash
pip install -r topics/03-prompting/code/requirements.txt
cp .env.example .env   # then fill in your keys
```
```python
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv()
model = init_chat_model("qwen/qwen3.8-27b", model_provider="groq")   # Day 1
# model = init_chat_model("openai/gpt-oss-20b", model_provider="groq") # Day 2
```

---
## Day 1 — Fundamentals

### Zero-shot
```python
print(model.invoke("what is aws in two lines?").content)
```

### One-shot
```python
prompt = """
Classify customer feedback as positive or negative.

Example:
Feedback: The product quality is excellent.
Label: Positive

Now classify:
Feedback: The delivery was delayed and unsatisfactory.
Label:
"""
print(model.invoke(prompt).content)        # → Negative
```

### Few-shot
```python
prompt = """
Classify message as technical or non-technical.

Message: The server is down and needs immediate attention.
category: Technical

Message: I was charged twice for my subscription this month.
category: Non-Technical

Message: I cannot connect to the database and need assistance.
category: Technical

Message : my payslip not updated.
category:
"""
print(model.invoke(prompt).content)        # → "category: Non-Technical"  (note: echoed the prefix)
```

### Role-based (+ generation params)
```python
prompt = """
Act as an expert Python trainer.
Explain Python from absolute zero with examples.
"""
config = {"temperature": 1, "top_p": 0.1, "max_tokens": 200}
print(model.invoke(prompt, **config).content)   # output stops at ~200 tokens
```

### Contextual
```python
prompt = """
our company is planning to migrate its on-premises infrastructure to the cloud.
we have two databases, one running on MySQL and the other on PostgreSQL.
suggest the suitable migration techniques in two lines.
"""
```
→ the answer named DMS + CDC + cutover, specific to the context given.

### Constraint-based
```python
prompt = """
Explain cloud computing
Follow these constraints while generating the answer:
1. Use simple English.
2. Provide the answer in bullet points.
3. Each bullet must contain a maximum of 10 words.
4. Avoid technical jargon.
5. Avoid adding any extra information.
"""
print(model.invoke(prompt, temperature=1, top_p=0.1, max_tokens=100).content)
```

### Structured (JSON with a schema)
```python
prompt = """
explain python.
Return answer in json format
{
    "explanation":
    "usecase" :
    "adaptability" :
}
"""
print(model.invoke(prompt).content)
```
Without the schema the model invented its own keys **and** wrapped the output in a ```` ```json ```` fence. With the schema the keys matched.

**Production upgrade (not in class, but the next step):**
```python
from pydantic import BaseModel
class PyInfo(BaseModel):
    explanation: str
    usecase: str
    adaptability: str
structured = model.with_structured_output(PyInfo)
obj = structured.invoke("explain python")   # → PyInfo object, already validated
```

---
## Day 2 — ChatPromptTemplate

### Without a template (raw SDK) vs with LangChain
```python
# Groq SDK: you hand-build the messages list every time
client.chat.completions.create(messages=[{"role": "user", "content": "..."}], model="openai/gpt-oss-20b")
# LangChain
model.invoke("what is aws in two lines?")
```

### Multi-variable template (system + example turn + new question)
```python
from langchain_core.prompts import ChatPromptTemplate

template = ChatPromptTemplate([
    ("system", "You are a helpful AI bot. Your name is {name}."),
    ("human",  "Hello, how are you doing?"),
    ("ai",     "I'm doing well, thanks!"),
    ("human",  "{user_input}"),
])
prompt_value = template.invoke({"name": "Bob", "user_input": "What is your name?"})
# ChatPromptValue(messages=[SystemMessage(...Bob.), HumanMessage(...), AIMessage(...), HumanMessage('What is your name?')])
print(model.invoke(prompt_value).content)     # → "I'm Bob—nice to meet you!"
```

### Chat history with a placeholder
```python
template = ChatPromptTemplate([
    ("system", "You are a helpful AI bot."),
    ("placeholder", "{conversation}"),        # == MessagesPlaceholder("conversation", optional=True)
])
prompt_value = template.invoke({"conversation": [
    ("human", "Hi!"),
    ("ai", "How can I assist you today?"),
    ("human", "Can you make me an ice cream sundae?"),
    ("ai", "No."),
]})
print(model.invoke(prompt_value).content)
```
**Observed:** the model replied with a full sundae recipe even though the history ended with the AI saying "No.". The last message was from `ai`, so the model just *continued* the conversation (see [gotchas](03-tricky-and-important.md)).

### Single-variable shortcut
```python
template = ChatPromptTemplate([
    ("system", "You are a helpful AI bot. Your name is Carl."),
    ("human", "{user_input}"),
])
model.invoke(template.invoke("Hello, there!"))   # == template.invoke({"user_input": "Hello, there!"})
```

### Chaining with LCEL (same thing, one line)
```python
chain = template | model
chain.invoke({"user_input": "Hello, there!"}).content
```

---
## Day 3 — Chains, the pipe operator, PromptTemplate
Source: [`code/day_3_chain_operator_prompt_templates.py`](code/day_3_chain_operator_prompt_templates.py) · [`.ipynb`](code/day-3-chain-operator-prompt-templates.ipynb)

### 1. Chain = template | model
```python
from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
load_dotenv()
model = init_chat_model("openai/gpt-oss-20b", model_provider="groq")

template = ChatPromptTemplate([
    ("system", "You are a helpful AI bot. Your name is Carl."),
    ("human", "{user_input}"),
])
chain = template | model              # RunnableSequence
response = chain.invoke("hello, there")   # one variable → plain string OK
print(response.content)               # → "Hello! 👋 I'm Carl, ..."
```
**Replaces the Day 2 two-step:** `prompt_value = template.invoke(...)` then `model.invoke(prompt_value)`.

### 2. PromptTemplate: plain text, one variable
```python
from langchain_core.prompts import PromptTemplate
prompt = PromptTemplate.from_template("explain {topic} in brief")
final = prompt.format(topic="aws")    # 'explain aws in brief'  ← a plain str
print(model.invoke(final).content)    # a str sent to a chat model becomes one HumanMessage
```

### 3. PromptTemplate: several variables (role + audience + task)
```python
prompt = PromptTemplate.from_template("""
    You are an experienced {role}.
    Explain {topic} for a {level} student.
    Give one real-world example.
""")
final_prompt = prompt.format(role="AWS Trainer", topic="Amazon rds", level="beginner")
print(model.invoke(final_prompt).content)
```
Role-based + instruction + constraint prompting (Day 1), packed into a reusable template.

### 4. One template, many inputs (loop)
```python
prompt = PromptTemplate.from_template("Explain {service} and its real-world use case in two lines.")
for service in ["s3", "ec2", "lambda", "vpc", "subne"]:   # "subne" typo: the model still guessed "subnet"
    print(service, llm.invoke(prompt.format(service=service)).content)
```

### ✨ Same thing, the production way (not in class)
```python
from langchain_core.output_parsers import StrOutputParser
chain = prompt | llm | StrOutputParser()            # output: str, not AIMessage
answers = chain.batch(
    [{"service": s} for s in ["s3", "ec2", "lambda", "vpc", "subnet"]],
    config={"max_concurrency": 3},                  # parallel, but rate-limit friendly
)
```
`batch` runs the calls in parallel (the loop runs them one by one), and the output is a list in the same order as the inputs.

---
## Day 4 — LCEL and output parsers
Source: [`code/day_4_lcel_output_parsers.py`](code/day_4_lcel_output_parsers.py) · [`.ipynb`](code/day-4-lcel-output-parsers.ipynb)

### 1. Without a parser: you get an AIMessage
```python
from langchain_core.prompts import PromptTemplate
prompt = PromptTemplate.from_template("Explain {topic} in one sentence.")
chain = prompt | model
response = chain.invoke({"topic": "AWS"})
print(type(response))              # <class 'langchain_core.messages.ai.AIMessage'>
print(response.response_metadata)  # token_usage, model_name, finish_reason, ...
```
**Observed:** `additional_kwargs` contained `reasoning_content`: gpt-oss "thinks" first, and Groq returns that reasoning separately from the answer.

### 2. StrOutputParser: just the text
```python
from langchain_core.output_parsers import StrOutputParser
chain = prompt | model | StrOutputParser()     # prompt → model → parser (LCEL)
chain.invoke({"topic": "AWS"})                  # → 'Amazon Web Services (AWS) is a cloud-computing platform ...'
```

### 3. CommaSeparatedListOutputParser
```python
from langchain_core.output_parsers import CommaSeparatedListOutputParser
prompt = PromptTemplate.from_template("Explain AWS in one sentence.")   # no variables
chain = prompt | model | CommaSeparatedListOutputParser()
chain.invoke({})        # no variables → pass an empty dict
```
**Observed:** `['Amazon Web Services (AWS) is a global cloud-computing platform that delivers on-demand computing power', 'storage', 'databases', ...]`.
The parser just **split a sentence on its commas**. The prompt never asked for a list, so the output was garbage. Fixed version:
```python
parser = CommaSeparatedListOutputParser()
prompt = PromptTemplate.from_template(
    "List 5 core AWS services.\n{format_instructions}",
    partial_variables={"format_instructions": parser.get_format_instructions()},
)   # format_instructions = "Your response should be a list of comma separated values, eg: `foo, bar, baz` ..."
(prompt | model | parser).invoke({})   # → ['EC2', 'S3', 'RDS', 'Lambda', 'VPC']
```

### 4. "You try JSON" (class exercise), solved
```python
from langchain_core.output_parsers import JsonOutputParser
parser = JsonOutputParser()
prompt = PromptTemplate.from_template(
    "Describe {topic}. Return JSON with keys: name, category, one_line_summary.\n{format_instructions}",
    partial_variables={"format_instructions": parser.get_format_instructions()},
)
(prompt | model | parser).invoke({"topic": "Amazon S3"})
# → {'name': 'Amazon S3', 'category': 'Storage', 'one_line_summary': '...'}   (a dict)
```
Typed version with validation:
```python
from pydantic import BaseModel
from langchain_core.output_parsers import PydanticOutputParser
class Service(BaseModel):
    name: str
    category: str
    launched: int
parser = PydanticOutputParser(pydantic_object=Service)   # same prompt pattern + parser.get_format_instructions()
```
Or skip parsing text altogether: `prompt | model.with_structured_output(Service)` (used in A02).

### 5. RunnableParallel: two chains, one input
```python
from langchain_core.runnables import RunnableParallel
prompt_a = PromptTemplate.from_template("Explain {topic} in one sentence.")
prompt_b = PromptTemplate.from_template("Give one real-world short use of {topic}.")
parallel_chain = RunnableParallel(
    explanation=prompt_a | model | StrOutputParser(),
    use_case=prompt_b | model | StrOutputParser(),
)
result = parallel_chain.invoke({"topic": "Amazon S3"})
result["explanation"], result["use_case"]       # both strings, produced concurrently
```

### 6. Class exercise: different values per branch, solved
```python
prompt_a = PromptTemplate.from_template("Explain {topic_a} in one sentence.")
prompt_b = PromptTemplate.from_template("Explain {topic_b} in one sentence.")
both = RunnableParallel(a=prompt_a | model | StrOutputParser(), b=prompt_b | model | StrOutputParser())
both.invoke({"topic_a": "python", "topic_b": "java"})   # one dict; each prompt uses its own key
```

### ✨ Production pattern (not in class): keep the input next to the outputs
```python
from langchain_core.runnables import RunnablePassthrough
chain = {"topic": RunnablePassthrough(), "summary": prompt_a | model | StrOutputParser()}
chain.invoke({"topic": "S3"})       # → {'topic': {'topic': 'S3'}, 'summary': '...'}
```
A dict in a chain becomes a `RunnableParallel` automatically.


# Sources

Class code is **copied into this repo**, so these notes never depend on an external repository.
The original links below are for reference only and may become private or disappear.

**Original class repo:** `CloudTechDevOps/GEN-AI` (https://github.com/CloudTechDevOps/GEN-AI)
**Snapshot:** commit `9e51c59`, 2026-12-10 (copied 2026-12-10)

| Local copy (this repo) | Original path | First / last commit |
|---|---|---|
| [`topics/01-llm-calling/code/practice.ipynb`](topics/01-llm-calling/code/practice.ipynb) + [`.py`](topics/01-llm-calling/code/practice.py) | `LLM-calling/practice.ipynb` | `47d5831` (12-02) → `bea2286` (12-09) |
| [`topics/02-langchain/code/calling_model.ipynb`](topics/02-langchain/code/calling_model.ipynb) + [`.py`](topics/02-langchain/code/calling_model.py) | `LangChain/calling_model.ipynb` | `b9429d4` (12-04) → `bea2286` (12-09) |
| [`topics/03-prompting/code/day-1-fundamentals-prompting.ipynb`](topics/03-prompting/code/day-1-fundamentals-prompting.ipynb) + [`.py`](topics/03-prompting/code/day_1_fundamentals_prompting.py) | `Prompting/Day-1-Fundamentals-Prompting.ipynb` | `4253b5e` (12-08) → `bea2286` (12-09) |
| [`topics/03-prompting/code/day-2-chat-prompt-templates.ipynb`](topics/03-prompting/code/day-2-chat-prompt-templates.ipynb) + [`.py`](topics/03-prompting/code/day_2_chat_prompt_templates.py) | `Prompting/Day-2-Chat-PromptTemplates.ipynb` | `bea2286` (12-09) → `9e51c59` (12-10) |
| [`topics/03-prompting/code/day-3-chain-operator-prompt-templates.ipynb`](topics/03-prompting/code/day-3-chain-operator-prompt-templates.ipynb) + [`.py`](topics/03-prompting/code/day_3_chain_operator_prompt_templates.py) | `Prompting/Day-3-Chain-operator-Prompttemplates.ipynb` | `9e51c59` (12-10) |

## How copies are made
- `.ipynb`: copied unchanged, outputs included (useful to see results without running anything).
- `.py`: generated from the notebook. Markdown cells become `#` comments, and notebook magics (`%pip …`) are commented out. Code cells are unchanged.
- No API keys are present in any copied file (checked before copying).

## Adding new class code
Copy files into `topics/NN-topic/code/`, add a row above with the original path + commit, and never link to the class repo as the *only* place something exists.

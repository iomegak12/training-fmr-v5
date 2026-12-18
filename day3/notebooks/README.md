# Day 3 notebooks

| Lab | Notebook | What it shows |
|---|---|---|
| 31 | `lab-31-persona-agents.ipynb` | Four persona agents (Developer, QA, Analyst, Architect) with persona-specific tools over an engineering workspace; structured output for the QA test strategy; choose a persona and solve a problem |
| 34 | `lab-34-prompt-evaluation-ab-testing.ipynb` | Prompt A vs B vs C: repeated runs, deterministic checks (key facts, traps, unsupported numbers), LLM-as-judge, reliability, scorecard, human review sheet |
| 35 | `lab-35-guardrails-and-human-review.ipynb` | PII masking, prompt-injection detection, spotlighting, structured output, output policy checks, and an agent that needs human approval before sending (LangChain middleware) |

The use case notebook (`01-fund-assistant-concepts.ipynb`) is inside the use case repository: `../usecase/contoso-fund-assistant/notebooks/`.

## Setup

1. Install **uv**: https://docs.astral.sh/uv/getting-started/installation/ (it installs Python 3.12 for you).
2. From this folder: `uv sync`. (Alternative without uv: Python 3.11+, then `pip install -r requirements.txt`.)
3. Set environment variables (values from your trainer). Never type a key into a notebook.

   | Variable | Required | Default |
   |---|---|---|
   | `AZURE_OPENAI_ENDPOINT` | yes | |
   | `AZURE_OPENAI_API_KEY` | yes | |
   | `AZURE_OPENAI_API_VERSION` | no | `2025-04-01-preview` |
   | `AZURE_OPENAI_CHAT_DEPLOYMENT` | no | `gpt-5.4-mini` |

   Windows PowerShell: `$env:AZURE_OPENAI_ENDPOINT="https://<resource>.openai.azure.com"`  
   macOS/Linux: `export AZURE_OPENAI_ENDPOINT="https://<resource>.openai.azure.com"`

4. Start Jupyter **from this folder**: `uv run jupyter notebook`, so that `data/` sits next to the notebooks.
5. Run the Setup cell first. It stops with a clear message if a variable is missing, and runs one small smoke test call.

## Notes

- `gpt-5.4-mini` is a reasoning model. It does not accept `temperature`, so the notebooks never set it. They set `reasoning_effort` instead (low for writing, medium for judging).
- Lab 34 writes `review_sheet.csv` next to the notebook for the human review step.
- The data in `data/` is static and fictional: `workspace/` (Module 7), `eval/` (Lab 34), `guardrails/` (Lab 35).

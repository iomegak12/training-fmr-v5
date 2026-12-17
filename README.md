# Prompt and Context Engineering: Hands-on Training

Course material for a two-day, hands-on workshop on prompt engineering and context engineering for software teams. It includes slide decks, copy-and-paste demo prompts and runnable Jupyter notebooks that use Azure OpenAI.

All sample code, logs, requirements and documents in this repository are **synthetic or fictional**. Do not replace them with client code, production data or personal information.

## Contents

| Day | Topic | Slides | Demo labs (copy and paste) | Notebooks |
|---|---|---|---|---|
| 1 | Prompt engineering | [Day1_Prompt_Engineering.pptx](day1/Day1_Prompt_Engineering.pptx) | Labs 1 to 11, in [day1/lab-demos/](day1/lab-demos/) | Labs 12 to 16, in [day1/notebooks/](day1/notebooks/) |
| 2 | Context engineering, RAG and agents | [Day2_Context_Engineering.pptx](day2/Day2_Context_Engineering.pptx) | Labs 17 to 23, in [day2/lab-demos/](day2/lab-demos/) | Labs 24 to 26, in [day2/notebooks/](day2/notebooks/) |

### Day 1: Prompt engineering

| Lab | Type | Topic |
|---|---|---|
| 01 | Demo | Same prompt, different models: code review comparison |
| 02 | Demo | Temperature and determinism experiment |
| 03 | Demo | Token counting and context limit exercise |
| 04 | Demo | Incident summary across model settings |
| 05 | Demo | Requirement summarization comparison |
| 06 | Demo | Prompt anatomy: rewrite a vague prompt into a precise one |
| 07 | Demo | Developer persona: secure code review prompt |
| 08 | Demo | QA persona: test scenario generation |
| 09 | Demo | Analyst persona: acceptance criteria generation |
| 10 | Demo | Structured vs unstructured output comparison |
| 11 | Demo | Spot and fix the prompt anti-patterns |
| 12 | Notebook | Few-shot prompting for consistent code review comments |
| 13 | Notebook | Secure code review chain: Analyze, Explain, Recommend |
| 14 | Notebook | Story breakdown chain: Epic, Stories, Tasks |
| 15 | Notebook | RCA chain: Logs, Analysis, RCA |
| 16 | Notebook | Reusable prompt template library |

### Day 2: Context engineering

| Lab | Type | Topic |
|---|---|---|
| 17 | Demo | Context selection for code review |
| 18 | Demo | Context compression: incident timeline |
| 19 | Demo | Multi-turn decision log |
| 20 | Demo | Large document map-reduce |
| 21 | Demo | Requirement, design and code consistency |
| 22 | Demo | Change impact analysis |
| 23 | Demo | Grounded answers that reduce hallucination |
| 24 | Notebook | RAG essentials with the OpenAI SDK and Chroma |
| 25 | Notebook | LangChain agents with RAG |
| 26 | Notebook | LangChain agents with tools |

The Day 2 notebooks use a fictional knowledge base, Contoso Mutual Fund. See [day2/notebooks/data/README.md](day2/notebooks/data/README.md).

## Repository layout

```text
.
├── day1/
│   ├── Day1_Prompt_Engineering.pptx
│   ├── lab-demos/          # Demo labs 01–11: prompts to paste into a chat playground
│   └── notebooks/          # Notebook labs 12–16 (openai SDK)
├── day2/
│   ├── Day2_Context_Engineering.pptx
│   ├── lab-demos/          # Demo labs 17–23
│   └── notebooks/          # Notebook labs 24–26 (openai, Chroma, LangChain)
│       ├── data/           # Fictional Contoso Mutual Fund documents, JSON and CSV
│       └── requirements.txt
└── *.md                    # Project documentation (this file, CONTRIBUTING, SECURITY, ...)
```

## Prerequisites

- An Azure OpenAI (or Azure AI Foundry) resource with these deployments:
  - `gpt-4.1-mini`, a non-reasoning model that accepts `temperature`
  - `gpt-5.4-mini`, a reasoning model that accepts `reasoning_effort` and not `temperature`
  - `text-embedding-3-small`, used by the Day 2 RAG notebooks
- Python 3.11 or later
- Jupyter Notebook or JupyterLab, or VS Code with the Jupyter extension
- A chat playground for the demo labs, such as the Azure AI Foundry chat playground

Your trainer will give you the endpoint, the API key and the deployment names.

## Quick start

### 1. Clone the repository and create a virtual environment

```bash
git clone https://github.com/iomegak12/training-fmr-v5.git
cd training-fmr-v5
python -m venv .venv
```

Activate it:

- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- macOS or Linux: `source .venv/bin/activate`

### 2. Install dependencies

```bash
pip install -r day2/notebooks/requirements.txt
```

This installs everything both days need. Day 1 only needs `openai` and `jupyter`.

### 3. Set environment variables

| Variable | Required | Default | Used by |
|---|---|---|---|
| `AZURE_OPENAI_ENDPOINT` | yes | | Day 1 and Day 2 |
| `AZURE_OPENAI_API_KEY` | yes | | Day 1 and Day 2 |
| `AZURE_OPENAI_API_VERSION` | no | `2025-04-01-preview` | Day 2 |
| `AZURE_OPENAI_CHAT_DEPLOYMENT` | no | `gpt-5.4-mini` | Day 2 |
| `AZURE_OPENAI_EMBEDDING_DEPLOYMENT` | no | `text-embedding-3-small` | Day 2 |

Windows PowerShell:

```powershell
$env:AZURE_OPENAI_ENDPOINT = "https://<resource>.openai.azure.com"
$env:AZURE_OPENAI_API_KEY  = "<your-key>"
```

macOS or Linux:

```bash
export AZURE_OPENAI_ENDPOINT="https://<resource>.openai.azure.com"
export AZURE_OPENAI_API_KEY="<your-key>"
```

Set the variables **before** you start Jupyter, in the same terminal. **Never type a key into a notebook cell or commit it to the repository.**

### 4. Start Jupyter from the notebook folder

```bash
cd day2/notebooks
jupyter notebook
```

Start Jupyter from the folder that holds the notebook, so that relative paths such as `data/` resolve. Run the **Setup** cell first. It checks your environment variables and makes one small test call.

### 5. Run the demo labs

Open a file in `lab-demos/`, then copy each prompt into a chat playground. Use the model and settings listed above the prompt, such as **Temperature 0** or **New chat**.

## Model notes

- `gpt-5.4-mini` is a reasoning model. It rejects `temperature`, so the notebooks send `reasoning_effort` to it instead.
- `gpt-4.1-mini` accepts `temperature`. The labs use `0` for repeatable output.
- Day 2 uses an in-memory Chroma vector store. Nothing is written to disk, and each notebook builds its own index in a few seconds.

## Documentation

| File | Purpose |
|---|---|
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to propose fixes and new labs |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | Common setup and runtime errors, with fixes |
| [SECURITY.md](SECURITY.md) | How to report a vulnerability or a leaked secret |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Expected behaviour in this project |
| [CHANGELOG.md](CHANGELOG.md) | History of changes |
| [LICENSE](LICENSE) | MIT License |

## License

This project is released under the [MIT License](LICENSE).

Contoso Mutual Fund and all of its schemes, people, figures and policies are fictional. Nothing in this repository is investment, tax or legal advice.

# Prompt, Context and AI-Assisted Engineering: Hands-on Training

Course material for a three-day, hands-on workshop for software teams. It covers prompt engineering, context engineering (RAG and agents) and AI-assisted software engineering. The material includes slide decks, copy-and-paste demo prompts, runnable Jupyter notebooks and an end-to-end use case: an agent with an MCP server, RAG, a FastAPI service and a React UI. Everything runs on Azure OpenAI.

All sample code, logs, requirements, documents and databases in this repository are **synthetic or fictional**. Do not replace them with client code, production data or personal information.

## Contents

| Day | Topic | Slides | Demo labs (copy and paste) | Notebooks | Extras |
|---|---|---|---|---|---|
| 1 | Prompt engineering | [Day1_Prompt_Engineering.pptx](day1/Day1_Prompt_Engineering.pptx) | Labs 01 to 11, [day1/lab-demos/](day1/lab-demos/) | Labs 12 to 16, [day1/notebooks/](day1/notebooks/) | |
| 2 | Context engineering, RAG and agents | [Day2_Context_Engineering.pptx](day2/Day2_Context_Engineering.pptx) | Labs 17 to 23, [day2/lab-demos/](day2/lab-demos/) | Labs 24 to 26, [day2/notebooks/](day2/notebooks/) | Slide examples, [day2/examples/](day2/examples/index.html) |
| 3 | AI-assisted engineering | [Day3_AI_Assisted_Engineering.pptx](day3/Day3_AI_Assisted_Engineering.pptx) | Labs 27 to 30, 32, 33, 37, 38, [day3/lab-demos/](day3/lab-demos/) | Labs 31, 34, 35, [day3/notebooks/](day3/notebooks/) | Use case, [day3/usecase/contoso-fund-assistant/](day3/usecase/contoso-fund-assistant/) |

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

[day2/examples/index.html](day2/examples/index.html) holds before-and-after prompts for the slides marked "See example ▸". Open it in a browser and copy any prompt into Chatbox.

### Day 3: AI-assisted engineering

| Lab | Type | Topic |
|---|---|---|
| 27 | Demo | Developer persona: secure review, refactoring and dependency analysis |
| 28 | Demo | QA persona: test strategy and automation planning |
| 29 | Demo | Analyst persona: story refinement and acceptance criteria |
| 30 | Demo | Architect persona: design comparison and modernization |
| 31 | Notebook | Persona agents (Developer, QA, Analyst, Architect) with persona-specific tools |
| 32 | Demo | Prompt A vs B vs C: evaluate before you ship |
| 33 | Demo | Guardrails and human review |
| 34 | Notebook | Prompt evaluation and A/B testing: deterministic checks, LLM-as-judge, scorecard, human review sheet |
| 35 | Notebook | Guardrails: PII masking, prompt-injection detection, output policy checks and human approval |
| 37 | Live build | Build the MCP server with VS Code Copilot Chat (agent mode) |
| 38 | Demo | Ask business questions end to end in the Fund Assistant UI |

### Day 3 use case: Contoso Fund Assistant

Business users ask questions about mutual fund transactions in plain language. A LangChain agent answers them by combining **MCP tools**, which query a read-only PostgreSQL database, with **RAG** over hand-written product guides. The agent runs behind a FastAPI service, and a React chat UI shows every tool call.

```mermaid
flowchart LR
    UI["React UI (Vite)<br/>localhost:5173"] -->|"SSE"| API["FastAPI agent<br/>localhost:8000"]
    API --> AG["LangChain agent<br/>Azure OpenAI"]
    AG -->|"MCP over HTTP"| MCP["MCP server<br/>localhost:8001/mcp"]
    AG --> RAG["Chroma index<br/>product guides"]
    MCP -->|"read-only login"| DB[("PostgreSQL 16<br/>Docker, port 5433")]
    VS["VS Code Copilot Chat"] -.-> MCP
```

The MCP server in `src/fund_mcp/` is **built live** during Lab 37 from a plan and a set of prompts. A reference solution in `solution/fund_mcp/` is the fallback. For the full guide, see the [use case README](day3/usecase/contoso-fund-assistant/README.md).

## Repository layout

```text
.
├── day1/
│   ├── Day1_Prompt_Engineering.pptx
│   ├── lab-demos/                # Demo labs 01–11 (paste into Chatbox)
│   └── notebooks/                # Notebook labs 12–16 (openai SDK)
├── day2/
│   ├── Day2_Context_Engineering.pptx
│   ├── examples/                 # Before-and-after prompt examples for the slides (HTML)
│   ├── lab-demos/                # Demo labs 17–23
│   └── notebooks/                # Notebook labs 24–26 (openai, Chroma, LangChain)
│       ├── data/                 # Fictional Contoso Mutual Fund documents, JSON and CSV
│       └── requirements.txt
├── day3/
│   ├── Day3_AI_Assisted_Engineering.pptx
│   ├── lab-demos/                # Demo labs 27–30, 32, 33, 37, 38
│   ├── notebooks/                # Notebook labs 31, 34, 35 (uv project)
│   │   └── data/                 # workspace/ (Lab 31), eval/ (Lab 34), guardrails/ (Lab 35)
│   └── usecase/
│       └── contoso-fund-assistant/   # MCP server, agent, FastAPI, React UI, PostgreSQL
└── *.md                          # Project documentation (this file, CONTRIBUTING, SECURITY, ...)
```

## Prerequisites

| Need | Day 1 | Day 2 | Day 3 notebooks | Day 3 use case |
|---|:-:|:-:|:-:|:-:|
| Azure OpenAI resource (see the deployments below) | ✓ | ✓ | ✓ | ✓ |
| [Chatbox](https://chatboxai.app), set up with your Azure OpenAI key, for the demo labs | ✓ | ✓ | ✓ | |
| Python 3.11 or later, with `pip` | ✓ | ✓ | | |
| [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs Python 3.12 for you | | | ✓ | ✓ |
| Docker Desktop (PostgreSQL) | | | | ✓ |
| Node.js 20 or later (React UI) | | | | ✓ |
| Latest VS Code, with Chat set up for Azure OpenAI ([BYOK guide](day3/usecase/contoso-fund-assistant/docs/copilot/01-setup-vscode-byok-azure-openai.md)) | | | | ✓ |

Azure OpenAI deployments:

| Deployment | Kind | Used by |
|---|---|---|
| `gpt-4.1-mini` | Non-reasoning model that accepts `temperature` | Days 1 and 3 demo labs, Day 1 notebooks |
| `gpt-5.4-mini` | Reasoning model that accepts `reasoning_effort`, not `temperature` | All days |
| `text-embedding-3-small` | Embeddings | Day 2 notebooks, Day 3 use case |
| `gpt-6.3-astra` | Optional showcase model | Day 3 use case notebook and VS Code showcase run |

Your trainer will give you the endpoint, the API key and the deployment names.

## Quick start

### 1. Clone the repository

```bash
git clone https://github.com/iomegak12/training-fmr-v5.git
cd training-fmr-v5
```

### 2. Set environment variables (Days 1 to 3 notebooks)

| Variable | Required | Default | Used by |
|---|---|---|---|
| `AZURE_OPENAI_ENDPOINT` | yes | | All notebooks |
| `AZURE_OPENAI_API_KEY` | yes | | All notebooks |
| `AZURE_OPENAI_API_VERSION` | no | `2025-04-01-preview` | Days 2 and 3 |
| `AZURE_OPENAI_CHAT_DEPLOYMENT` | no | `gpt-5.4-mini` | Days 2 and 3 |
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

Set the variables **before** you start Jupyter, in the same terminal. **Never type a key into a notebook cell or commit it to the repository.** The Day 3 use case reads its settings from a `.env` file instead (see step 5).

### 3. Days 1 and 2: pip and a virtual environment

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS or Linux:     source .venv/bin/activate
pip install -r day2/notebooks/requirements.txt
cd day2/notebooks
jupyter notebook
```

This installs everything both days need. Day 1 only needs `openai` and `jupyter`.

### 4. Day 3 notebooks: uv

```bash
cd day3/notebooks
uv sync
uv run jupyter notebook
```

If you can't use uv, use Python 3.11 or later and run `pip install -r requirements.txt` instead.

### 5. Day 3 use case

```bash
cd day3/usecase/contoso-fund-assistant
cp .env.example .env              # PowerShell: Copy-Item .env.example .env, then add your endpoint and key
docker compose up -d              # PostgreSQL on host port 5433; wait until "docker compose ps" shows healthy
uv sync
uv run python scripts/build_index.py
uv run python scripts/use_solution.py   # skip this if you are building the MCP server live in Lab 37
uv run pytest -q                  # 29 tests should pass
```

Then start each service in its own terminal:

| Terminal | Command | URL |
|---|---|---|
| 1. MCP server | `uv run fund-mcp-server` | http://127.0.0.1:8001/mcp |
| 2. Agent API | `uv run fund-api` | http://127.0.0.1:8000/docs |
| 3. React UI | `cd frontend`, then `npm install` (the first time) and `npm run dev` | http://localhost:5173 |

### Running the notebooks and demo labs

- Start Jupyter from the folder that holds the notebook, so that relative paths such as `data/` resolve. Run the **Setup** cell first. It checks your configuration and makes one small test call.
- For the demo labs, open a file in `lab-demos/` and copy each prompt into Chatbox. Use the model and settings listed above the prompt, such as **Temperature 0**, **Reasoning effort: medium** or **New chat**.

## Model notes

- `gpt-5.4-mini` is a reasoning model. It rejects `temperature`, so the notebooks send `reasoning_effort` to it instead.
- `gpt-4.1-mini` accepts `temperature`. The labs use `0` for repeatable output, except where a lab deliberately raises it.
- Day 2 builds its Chroma index in memory. The Day 3 use case saves its index to `.chroma/`, and you rebuild it with `scripts/build_index.py`.
- If a deployment doesn't support reasoning effort, set `AZURE_OPENAI_REASONING_EFFORT=` (empty) in the use case's `.env`.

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

Contoso Mutual Fund and all of its schemes, investors, people, figures and policies are fictional. Nothing in this repository is investment, tax or legal advice.

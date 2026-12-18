# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Entries are grouped by release date, because the course ships one training day at a time.

## [Unreleased]

Nothing yet.

## [2026-12-18] Day 3: AI-assisted engineering

### Added

- Slide deck `day3/Day3_AI_Assisted_Engineering.pptx`.
- Persona demo labs: 27 (Developer: secure review, refactoring, dependencies), 28 (QA: test strategy and automation), 29 (Analyst: story refinement and acceptance criteria) and 30 (Architect: design comparison and modernization).
- Notebook lab 31: persona agents with persona-specific tools over a fictional engineering workspace (`day3/notebooks/data/workspace/`).
- Demo lab 32 and notebook lab 34: evaluating prompts A, B and C with repeated runs, deterministic checks, LLM-as-judge, a scorecard and a human review sheet.
- Demo lab 33 and notebook lab 35: guardrails, including PII masking, prompt-injection detection, spotlighting, output policy checks and a human-approval step using LangChain middleware.
- Demo lab 37: building the MCP server live with VS Code Copilot Chat in agent mode.
- Demo lab 38: business questions asked end to end in the Fund Assistant UI.
- `day3/notebooks/` as a uv project (`pyproject.toml`, `uv.lock`, `.python-version` 3.12), with `requirements.txt` as a pip fallback.
- Use case `day3/usecase/contoso-fund-assistant/`:
  - PostgreSQL 16 in Docker, with schema, seed data and a read-only `mcp_reader` role.
  - A deterministic data generator (seed 42) with about 21,000 fictional transactions.
  - Seven hand-written product guides and a persisted Chroma RAG index.
  - A LangChain agent, a FastAPI service with SSE streaming, and a React and Vite chat UI with an activity panel.
  - An MCP server skeleton for the live build, a reference solution with a read-only SQL guard, and acceptance tests.
  - VS Code setup: a BYOK Azure OpenAI guide, `.vscode/mcp.json`, `.github/copilot-instructions.md`, the `/build-mcp-server` prompt file, the implementation plan and the build prompts.
  - A concepts notebook, `notebooks/01-fund-assistant-concepts.ipynb`.

### Changed

- The README covers all three days. It adds a Day 3 lab table, use case overview, prerequisites matrix and uv quick start, and names Chatbox as the demo-lab client.
- `.gitignore` adds Node.js and Vite output, the persisted `.chroma/` index, the Lab 34 `review_sheet.csv` and `fund_mcp.bak*/` backups. Its `.vscode/` rule now applies only at the repository root.
- CONTRIBUTING, TROUBLESHOOTING, SECURITY and CODE_OF_CONDUCT cover Day 3: uv, Docker, the MCP server, VS Code BYOK and the read-only database rules.

## [2026-12-17] Day 2: Context engineering

### Added

- Slide deck `day2/Day2_Context_Engineering.pptx`.
- Demo labs 17 to 23: context selection, context compression, multi-turn decision log, map-reduce over large documents, requirement-design-code consistency, change impact analysis and grounded answers.
- Notebook lab 24: RAG essentials with the OpenAI SDK (Azure) and an in-memory Chroma store.
- Notebook lab 25: LangChain RAG chain compared with a retrieval agent, plus multi-turn memory.
- Notebook lab 26: LangChain agent with deterministic tools for NAV lookup, exit load and SIP, with structured output.
- Fictional Contoso Mutual Fund knowledge base in `day2/notebooks/data/`: seven Markdown documents, `fund_master.json` and `nav_history.csv`.
- `day2/notebooks/requirements.txt` and `day2/notebooks/README.md`.
- `day2/examples/`: before-and-after prompt examples, as HTML pages, for the slides marked "See example ▸".
- Project documentation: `README.md`, `LICENSE` (MIT), `.gitignore`, `CONTRIBUTING.md`, `CHANGELOG.md`, `TROUBLESHOOTING.md`, `SECURITY.md` and `CODE_OF_CONDUCT.md`.

## [2026-12-16] Day 1: Prompt engineering

### Added

- Slide deck `day1/Day1_Prompt_Engineering.pptx`.
- Demo labs 01 to 11: model comparison, temperature and determinism, token counting, incident summaries, requirement summaries, prompt anatomy, developer, QA and analyst personas, structured output and prompt anti-patterns.
- Notebook lab 12: few-shot code review comments.
- Notebook lab 13: secure code review chain (Analyze, Explain, Recommend).
- Notebook lab 14: story breakdown chain (Epic, Stories, Tasks).
- Notebook lab 15: RCA chain (Logs, Analysis, RCA).
- Notebook lab 16: reusable prompt template library with a regression check.

[Unreleased]: https://github.com/iomegak12/training-fmr-v5/compare/main...HEAD
[2026-12-18] Day 3: AI-assisted engineering: https://github.com/iomegak12/training-fmr-v5/compare/0a4f81e...main
[2026-12-17] Day 2: Context engineering: https://github.com/iomegak12/training-fmr-v5/compare/552d151...0a4f81e
[2026-12-16] Day 1: Prompt engineering: https://github.com/iomegak12/training-fmr-v5/commit/552d151

# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Entries are grouped by release date, because the course ships one training day at a time.

## [Unreleased]

### Added

- `README.md` with the course overview, lab index, prerequisites and quick start.
- `LICENSE` (MIT).
- `.gitignore` for Python, Jupyter, virtual environments, secrets, Chroma stores and Office temp files.
- `CONTRIBUTING.md`, `CHANGELOG.md`, `TROUBLESHOOTING.md`, `SECURITY.md` and `CODE_OF_CONDUCT.md`.

## [2026-12-17] Day 2: Context engineering

### Added

- Slide deck `day2/Day2_Context_Engineering.pptx`.
- Demo labs 17 to 23: context selection, context compression, multi-turn decision log, map-reduce over large documents, requirement-design-code consistency, change impact analysis and grounded answers.
- Notebook lab 24: RAG essentials with the OpenAI SDK (Azure) and an in-memory Chroma store.
- Notebook lab 25: LangChain RAG chain compared with a retrieval agent, plus multi-turn memory.
- Notebook lab 26: LangChain agent with deterministic tools for NAV lookup, exit load and SIP, with structured output.
- Fictional Contoso Mutual Fund knowledge base in `day2/notebooks/data/`: seven Markdown documents, `fund_master.json` and `nav_history.csv`.
- `day2/notebooks/requirements.txt` and `day2/notebooks/README.md`.

## [2026-12-16] Day 1: Prompt engineering

### Added

- Slide deck `day1/Day1_Prompt_Engineering.pptx`.
- Demo labs 01 to 11: model comparison, temperature and determinism, token counting, incident summaries, requirement summaries, prompt anatomy, developer, QA and analyst personas, structured output and prompt anti-patterns.
- Notebook lab 12: few-shot code review comments.
- Notebook lab 13: secure code review chain (Analyze, Explain, Recommend).
- Notebook lab 14: story breakdown chain (Epic, Stories, Tasks).
- Notebook lab 15: RCA chain (Logs, Analysis, RCA).
- Notebook lab 16: reusable prompt template library with a regression check.

[Unreleased]: https://github.com/iomegak12/training-fmr-v5/compare/81f4bbd...HEAD
[2026-12-17] Day 2: Context engineering: https://github.com/iomegak12/training-fmr-v5/compare/552d151...81f4bbd
[2026-12-16] Day 1: Prompt engineering: https://github.com/iomegak12/training-fmr-v5/commit/552d151

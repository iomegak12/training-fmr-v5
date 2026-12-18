# Contributing

Thank you for helping improve this training material. Fixes to typos, broken prompts, notebook bugs, use case code and unclear instructions are all welcome, and so are new labs.

By taking part you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Ways to contribute

- **Report a problem.** Open an issue that names the day, the lab number and the file. Say what you expected and what happened, and include the error text. Remove any keys or endpoints first.
- **Fix something.** For small changes, open a pull request directly.
- **Propose a new lab.** Open an issue first and describe the learning objective, the module it belongs to and the models it needs. This avoids duplicated work.

## Development setup

Follow [Quick start](README.md#quick-start) in the README. In short:

| Area | Tooling | Setup |
|---|---|---|
| Days 1 and 2 notebooks | pip and venv, Python 3.11 or later | `pip install -r day2/notebooks/requirements.txt` |
| Day 3 notebooks | uv (Python 3.12) | `cd day3/notebooks` then `uv sync` |
| Day 3 use case | uv, Docker Desktop, Node.js 20 or later | `cd day3/usecase/contoso-fund-assistant`, `cp .env.example .env`, `docker compose up -d`, `uv sync`, then `cd frontend` and `npm install` |

Set `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_API_KEY` in your shell for the notebooks, or in `.env` for the use case.

## Content rules

These rules keep the material safe to share and consistent for every learner.

1. **Synthetic data only.** Never add real client code, production logs, customer records, personal data or internal documents. Invent realistic examples instead. Use `Contoso` or another clearly fictional name for organisations.
2. **No secrets.** Read endpoints and keys from environment variables or `.env`. Never hard-code them, and never leave them in notebook output. Add every new setting to `.env.example` with an empty or placeholder value.
3. **Static source data.** Files under `day2/notebooks/data/`, `day3/notebooks/data/` and `data/product-guides/` are hand-written and fixed, so every learner sees the same text. If you change a value in a document, update the matching JSON and CSV files too.
4. **Deterministic generated data.** The use case's `data/seed/` files come from `scripts/generate_data.py` with seed 42. Change the generator, never the CSV files directly. Keep the NAVs for 1 to 15 December 2026 the same as in the Day 2 notebooks, and keep the built-in stories (the 5 November SIP failures, ELSS lock-in rejections, the March redemption spike and pending December transactions) that Lab 38 depends on.
5. **Respect model differences.** Do not send `temperature` to reasoning models such as `gpt-5.4-mini`. Use `reasoning_effort` for them.
6. **Keep the MCP server read-only.** The MCP server must connect as `mcp_reader` and go through `sql_guard.validate_readonly_sql`. Never point `MCP_DATABASE_URL` at the admin login, and never weaken the guard to make a demo pass.
7. **No investment, tax or legal advice.** The Contoso material is fictional and must stay clearly marked as fictional.

## Conventions

### File naming

| Type | Pattern | Example |
|---|---|---|
| Demo lab | `dayN/lab-demos/demo-lab-NN-short-kebab-title.md` | `demo-lab-32-prompt-a-b-c-evaluation.md` |
| Notebook | `dayN/notebooks/lab-NN-short-kebab-title.ipynb` | `lab-35-guardrails-and-human-review.ipynb` |
| Slide example | `day2/examples/slide-NN.html`, linked from `index.html` | `slide-12.html` |

Lab numbers run across the whole course, not per day. Use the next free number.

### Demo lab files

Start with a level-one heading `# Lab N demo prompts: <title>`. Put **Model:** and **Settings:** lines above every prompt, and place the prompt itself in a ` ```text ` fenced block so it can be copied into Chatbox in one click.

`day3/lab-demos/demo-lab-37-live-build-mcp-server-copilot.md` is a copy of the use case's `docs/copilot/03-mcp-server-build-prompts.md`. If you change one, change the other.

### Notebooks

- The first cell is a Markdown header with the lab number, module, models and objective, and a note that all data is synthetic.
- The first code cell is **Setup**. It reads environment variables, fails with a clear message when one is missing, and makes one small test call.
- **Clear all outputs before you commit.** In Jupyter, use *Kernel → Restart Kernel and Clear All Outputs*. From the command line:

  ```bash
  jupyter nbconvert --clear-output --inplace path/to/notebook.ipynb
  ```

- Run the notebook top to bottom on a fresh kernel before you open a pull request.

### Python dependencies

- **Day 3 (uv projects):** add packages with `uv add <package>`, which updates `pyproject.toml` and `uv.lock`. Commit both files. In `day3/notebooks/`, also update `requirements.txt` so the pip fallback keeps working.
- **Days 1 and 2:** edit `day2/notebooks/requirements.txt`.

### Day 3 use case

- **Keep `src/fund_mcp/` as the empty skeleton** (only `README.md`) so learners can build it live in Lab 37. Put changes to the MCP server in `solution/fund_mcp/`. To test them, run `uv run python scripts/use_solution.py`. Before you commit, run `uv run python scripts/reset_mcp_skeleton.py` and delete the `src/fund_mcp.bak-*` folder it creates.
- Run the acceptance tests against the solution: `uv run pytest -q`. All tests must pass. If you add an MCP tool, add a test for it.
- If you change `docs/copilot/02-mcp-server-implementation-plan.md`, check that the prompts in `03-mcp-server-build-prompts.md` and `.github/prompts/build-mcp-server.prompt.md` still match it.
- Frontend: run `npm run build` in `frontend/` to check that it builds. Do not commit `node_modules/` or `dist/`.
- If you change `db/init/` or the seed data, reset the database with `docker compose down -v` and then `docker compose up -d`, and check the Lab 38 questions again.

### Writing style

Use short sentences, plain English and the active voice. Explain why a step matters, not only what to type.

## Using AI assistants

You may use Copilot, Claude, ChatGPT or other assistants to draft content. You are responsible for everything you submit: review it, run it and check its facts against the data. Do not paste anything into an assistant that you could not put in this public repository.

## Pull request process

1. Create a branch from `main`, for example `fix/lab-13-json-parse` or `feat/lab-39-eval-harness`.
2. Keep each pull request focused on one lab or one fix.
3. Add an entry under `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md).
4. In the pull request description, say what changed, which labs it affects and how you tested it.
5. Check the following before you submit:
   - [ ] Notebook outputs are cleared.
   - [ ] No keys, endpoints, `.env` files or personal data appear in any file.
   - [ ] All data is synthetic or fictional.
   - [ ] `src/fund_mcp/` contains only `README.md`.
   - [ ] `uv run pytest -q` passes in the use case, if you changed it.
   - [ ] `uv.lock` is updated, if you changed Day 3 dependencies.
   - [ ] The README lab tables are updated, if you added or renamed a lab.

A maintainer will review your pull request and may ask for changes.

## Questions

For setup problems, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md) first. If that does not help, open an issue.

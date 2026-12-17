# Contributing

Thank you for helping improve this training material. Fixes to typos, broken prompts, notebook bugs and unclear instructions are all welcome, and so are new labs.

By taking part you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Ways to contribute

- **Report a problem.** Open an issue that names the lab number and file, says what you expected and what happened, and includes the error text. Remove any keys or endpoints first.
- **Fix something.** For small changes, open a pull request directly.
- **Propose a new lab.** Open an issue first and describe the learning objective, the module it belongs to and the models it needs. This avoids duplicated work.

## Development setup

Follow [Quick start](README.md#quick-start) in the README. In short:

```bash
python -m venv .venv
# activate it, then:
pip install -r day2/notebooks/requirements.txt
```

Set `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_API_KEY` in your shell, then start Jupyter from the notebook's folder.

## Content rules

These rules keep the material safe to share and consistent for every learner.

1. **Synthetic data only.** Never add real client code, production logs, customer records, personal data or internal documents. Invent realistic examples instead. Use `Contoso` or another clearly fictional name for organisations.
2. **No secrets.** Read endpoints and keys from environment variables. Never hard-code them, and never leave them in notebook output.
3. **Static source data.** Files in `day2/notebooks/data/` are hand-written and fixed, so every learner indexes the same text. If you change a value in a document, update `fund_master.json` and `nav_history.csv` to match.
4. **Respect model differences.** Do not send `temperature` to reasoning models such as `gpt-5.4-mini`. Use `reasoning_effort` for them.
5. **No investment, tax or legal advice.** The Contoso material is fictional and must stay clearly marked as fictional.

## Conventions

### File naming

| Type | Pattern | Example |
|---|---|---|
| Demo lab | `dayN/lab-demos/demo-lab-NN-short-kebab-title.md` | `demo-lab-06-prompt-anatomy-rewrite-vague-to-precise.md` |
| Notebook | `dayN/notebooks/lab-NN-short-kebab-title.ipynb` | `lab-24-rag-essentials.ipynb` |

Lab numbers run across the whole course, not per day. Use the next free number.

### Demo lab files

Start with a level-one heading `# Lab N demo prompts: <title>`. Put **Model:** and **Settings:** lines above every prompt, and place the prompt itself in a ` ```text ` fenced block so it can be copied in one click.

### Notebooks

- The first cell is a Markdown header with the lab number, module, models and objective, and a note that all data is synthetic.
- The first code cell is **Setup**. It reads environment variables, fails with a clear message when one is missing, and makes one small test call.
- **Clear all outputs before you commit.** In Jupyter, use *Kernel → Restart Kernel and Clear All Outputs*. From the command line:

  ```bash
  jupyter nbconvert --clear-output --inplace path/to/notebook.ipynb
  ```

- Run the notebook top to bottom on a fresh kernel before you open a pull request.

### Writing style

Use short sentences, plain English and the active voice. Explain why a step matters, not only what to type.

## Pull request process

1. Create a branch from `main`, for example `fix/lab-13-json-parse` or `feat/lab-27-eval-harness`.
2. Keep each pull request focused on one lab or one fix.
3. Add an entry under `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md).
4. In the pull request description, say what changed, which labs it affects and how you tested it.
5. Check the following before you submit:
   - [ ] Notebook outputs are cleared.
   - [ ] No keys, endpoints or personal data appear in any file.
   - [ ] All data is synthetic or fictional.
   - [ ] The README lab tables are updated if you added or renamed a lab.

A maintainer will review your pull request and may ask for changes.

## Questions

For setup problems, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md) first. If that does not help, open an issue.

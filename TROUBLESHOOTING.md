# Troubleshooting

Common problems when you set up and run the labs and the Day 3 use case, and how to fix them. If your problem is not listed, open an issue and include the day, the lab number, the full error text and your operating system. **Remove keys and endpoints before you paste anything.**

- [Quick checklist](#quick-checklist)
- [Environment variables](#environment-variables)
- [Installation (pip and uv)](#installation-pip-and-uv)
- [Azure OpenAI errors](#azure-openai-errors)
- [Notebooks](#notebooks)
- [Day 3 use case: database](#day-3-use-case-database)
- [Day 3 use case: MCP server, API and UI](#day-3-use-case-mcp-server-api-and-ui)
- [VS Code Copilot Chat (Lab 37)](#vs-code-copilot-chat-lab-37)
- [Demo labs and Chatbox](#demo-labs-and-chatbox)
- [Slides and examples](#slides-and-examples)

## Quick checklist

Check these first:

1. **Days 1 and 2:** the virtual environment is active. `python -c "import sys; print(sys.prefix)"` prints a path inside `.venv`.
2. **Day 3:** you ran `uv sync` in the folder you are working in (`day3/notebooks/` or the use case folder), and you start tools with `uv run ...`.
3. The environment variables are visible to Python: `python -c "import os; print(bool(os.environ.get('AZURE_OPENAI_ENDPOINT')), bool(os.environ.get('AZURE_OPENAI_API_KEY')))"` prints `True True`. The use case reads `.env` instead.
4. You started Jupyter from the same terminal, **after** you set the variables, and from the notebook's own folder.
5. You ran the **Setup** cell first.
6. **Use case:** `docker compose ps` shows the database as `healthy`, and the MCP server is running before you start the API.

---

## Environment variables

### `RuntimeError: Set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY ...`

**Cause:** the Jupyter kernel cannot see the variables. Variables you set in one terminal are not visible in another terminal, or in a Jupyter server that was already running.

**Fix:**

1. Stop Jupyter.
2. Set the variables in the terminal you will use to start Jupyter:

   ```powershell
   # Windows PowerShell
   $env:AZURE_OPENAI_ENDPOINT = "https://<resource>.openai.azure.com"
   $env:AZURE_OPENAI_API_KEY  = "<your-key>"
   ```

   ```bash
   # macOS or Linux
   export AZURE_OPENAI_ENDPOINT="https://<resource>.openai.azure.com"
   export AZURE_OPENAI_API_KEY="<your-key>"
   ```

3. Start Jupyter again from that same terminal.

**In VS Code:** VS Code reads environment variables when it starts. Set them, then fully restart VS Code. Reloading the window is not enough.

### The use case says a setting is missing

The use case reads `day3/usecase/contoso-fund-assistant/.env`, not your shell. Copy `.env.example` to `.env` in that folder, fill in `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_API_KEY`, then restart the MCP server and the API.

### Variables disappear after I close the terminal

`$env:` and `export` only last for the current session. To keep a variable on Windows, run `setx AZURE_OPENAI_ENDPOINT "https://..."` and then open a **new** terminal. On macOS or Linux, add the `export` lines to `~/.bashrc` or `~/.zshrc`. Do this only on a personal machine, never on a shared one.

---

## Installation (pip and uv)

### `ModuleNotFoundError: No module named 'openai'` (or `langchain`, `chromadb`, `pandas`)

The kernel is using a different Python from the one you installed packages into.

- **Days 1 and 2:** activate `.venv` and run `pip install -r day2/notebooks/requirements.txt` again.
- **Day 3:** run `uv sync` in the right folder, then start Jupyter with `uv run jupyter notebook`, not a global `jupyter`.
- In VS Code, choose the `.venv` interpreter of that folder as the kernel. If it is not in the list, register it:

  ```bash
  python -m pip install ipykernel
  python -m ipykernel install --user --name training-venv
  ```

### `uv: command not found` / `'uv' is not recognized`

Install uv from https://docs.astral.sh/uv/getting-started/installation/, then open a **new** terminal so that the updated `PATH` is picked up. On Windows you can also run `winget install astral-sh.uv`.

### `uv sync` fails behind a corporate proxy

Set `HTTPS_PROXY` (and, if needed, `SSL_CERT_FILE` for your company's root certificate) before you run `uv sync`. Running `uv sync --native-tls` makes uv use the operating system's certificate store.

### `ModuleNotFoundError: No module named 'langgraph'`

Lab 25 and the Day 3 code use `langgraph`. `langchain` 1.x installs it as a dependency. If you upgraded or pinned packages by hand, run `pip install -U langchain langgraph`, or run `uv sync` for Day 3.

### `chromadb` fails to install on Windows

Upgrade pip first with `python -m pip install -U pip`, then install again. If you see a compiler error, use Python 3.11 or 3.12. Very new Python releases may not have prebuilt wheels yet. uv uses Python 3.12 by default, which avoids this problem.

### `Activate.ps1 cannot be loaded because running scripts is disabled`

Allow local scripts for your user, then activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

---

## Azure OpenAI errors

| Error | Likely cause | Fix |
|---|---|---|
| `401 Unauthorized` / `Access denied due to invalid subscription key` | Wrong key, or the key belongs to a different resource | Copy the key again from the trainer or the Azure portal. Check that you did not include extra spaces or quotes. |
| `404 Resource not found` / `DeploymentNotFound` | The deployment name does not match | The code uses **deployment** names, not model names. Set `AZURE_OPENAI_CHAT_DEPLOYMENT` and `AZURE_OPENAI_EMBEDDING_DEPLOYMENT` to the names in your resource. |
| `404` on every call | Endpoint has the wrong form | Use `https://<resource>.openai.azure.com`, with no path. Day 1 appends `/openai/v1` itself. |
| `429 Too Many Requests` / `RateLimitReached` | The tokens-per-minute quota is used up, which is common when a whole class runs a cell at once. Lab 34 makes many calls. | Wait 30 to 60 seconds and run the cell again. In Lab 34, lower `N_RUNS` (default `3`). Trainers can raise the deployment's TPM quota. |
| `400 Unsupported parameter: 'temperature'` | `temperature` was sent to a reasoning model such as `gpt-5.4-mini` | Remove `temperature`. Use `reasoning_effort="low"`, `"medium"` or `"high"` instead. |
| `400 Unsupported parameter: 'reasoning_effort'` | `reasoning_effort` was sent to a non-reasoning model, for example during a showcase run | In the use case, set `AZURE_OPENAI_REASONING_EFFORT=` (empty) in `.env` and restart the API. |
| `400 ... 'messages' must contain the word 'json'` | `response_format={"type": "json_object"}` was used without mentioning JSON in the prompt | Add "Return JSON" to the system or user message. |
| `400 content_filter` / `ResponsePolicyViolation` | Azure's content filter blocked the prompt or the reply | Security and guardrail labs (7, 27, 33, 35) discuss vulnerabilities and prompt injection. Rephrase the prompt, or ask the trainer to check the resource's filter settings. |
| `APIConnectionError` / timeouts | Proxy, VPN or firewall | Check your corporate proxy settings (`HTTPS_PROXY`). Try a different network, or ask IT to allow `*.openai.azure.com`. |

---

## Notebooks

### `FileNotFoundError: data/...`

Jupyter was started from the wrong folder. The notebooks expect `data/` to sit next to them. Run `cd day2/notebooks` (or `cd day3/notebooks`) before you start Jupyter. In VS Code, open the notebook and make sure the kernel's working directory is the notebook's folder. This is the default setting.

### `NameError: name 'client' is not defined` (or `ask`, `llm`)

You skipped the Setup cell, or the kernel restarted. Run the notebook from the top: *Run → Run All Above Selected Cell*.

### `json.JSONDecodeError` in a chain step (Labs 13 to 15)

The model returned text around the JSON, or returned incomplete JSON. This is a teaching point, which is why the chains include validation gates. Run the cell again. If it keeps failing, check that `json_output=True` is set for that step.

### Results differ from the trainer's screen

This is expected. Reasoning models are not deterministic, and even `temperature=0` does not guarantee identical output. Compare the **structure and quality** of the answers, not the exact words. Lab 34 measures this variation on purpose.

### Lab 25, 26 or 31: the agent loops or makes many tool calls

Restart the kernel and run again. If it keeps happening, ask a narrower question. Lab 26's error-handling section shows how tools should return clear messages instead of raising exceptions.

### The Day 2 Chroma index is empty, or retrieval returns nothing

The Day 2 index is in memory and is lost when the kernel restarts. Run the indexing cells again before you query.

### Lab 34: `PermissionError` when it writes `review_sheet.csv`

The file is open in Excel, which locks it. Close it and run the cell again.

### Lab 35: the agent stops and waits

This is the human-approval step. The agent pauses before `send_investor_reply` runs. Approve, edit or reject the call in the next cell, as the notebook explains.

---

## Day 3 use case: database

Run these commands from `day3/usecase/contoso-fund-assistant/`.

| Symptom | Cause | Fix |
|---|---|---|
| `docker: command not found`, or `error during connect` / `pipe/dockerDesktopLinuxEngine` | Docker Desktop is not installed or not running | Start Docker Desktop and wait until it reports that it is running, then run `docker compose up -d` again. |
| `docker compose ps` never shows `healthy` | The first start is still loading the seed data, or the init failed | Wait one minute. Then run `docker compose logs postgres` and look for `ERROR`. |
| `Bind for 0.0.0.0:5433 failed: port is already allocated` | Something else is using port 5433 | Stop that service, or change the host port in `docker-compose.yml` **and** in `MCP_DATABASE_URL` in `.env`. |
| `PoolTimeout` / `connection refused` from the MCP server | The database is not running, or `.env` points to the wrong port | Run `docker compose up -d`. The database is on host port **5433**, not 5432. |
| `password authentication failed for user "mcp_reader"` | The volume was created before the read-only role existed, or the password was changed | Run `docker compose down -v`, then `docker compose up -d`. This deletes the database and reloads it. |
| Changes to `db/init/` or `data/seed/` are not visible | The init scripts run only on an **empty** volume | Run `docker compose down -v`, then `docker compose up -d`. |
| `permission denied for table ...` / `cannot execute ... in a read-only transaction` | The MCP server is read-only by design | This is expected for anything other than `SELECT`. Do not switch to the admin login. |

---

## Day 3 use case: MCP server, API and UI

| Symptom | Fix |
|---|---|
| `uv run fund-mcp-server` fails with `ModuleNotFoundError: fund_mcp.server` | `src/fund_mcp/` is still the empty skeleton. Finish the live build (Lab 37), or run `uv run python scripts/use_solution.py`. |
| `uv run pytest -q` fails or reports errors on import | Same cause: the MCP server is not built yet. Check that the database is healthy too, because the tests query it. |
| UI shows **MCP not connected** | Start the MCP server (`uv run fund-mcp-server`), then select **Reconnect MCP** in the UI. This calls `POST /api/reload`. |
| UI shows **Guides: 0 chunks** | Run `uv run python scripts/build_index.py`, then restart the API. Run it again whenever a product guide changes. |
| `http://127.0.0.1:8000/api/health` reports the MCP server as disconnected | The API connects to MCP once, at startup. Start the services in order (database, then MCP server, then API), or select **Reconnect MCP** after you start the MCP server. Check `MCP_SERVER_URL` in `.env`. |
| `http://127.0.0.1:8001/mcp` shows an error in the browser | This is normal. MCP endpoints expect an MCP client, not a browser. Check `http://127.0.0.1:8001/health` instead. |
| Browser console shows a CORS error | The UI's address must be listed in `CORS_ORIGINS` in `.env`, for example `http://localhost:5173`. Restart the API after you change it. |
| `npm: command not found`, or Vite fails with a syntax error | Install Node.js 20 or later and open a new terminal. Check your version with `node -v`. |
| `npm install` fails behind a proxy | Run `npm config set proxy http://<proxy>:<port>` and `npm config set https-proxy http://<proxy>:<port>`. |
| Port 8000, 8001 or 5173 is already in use | Change `API_PORT` or `MCP_PORT` in `.env`, and the port in `frontend/vite.config.js`. Keep `MCP_SERVER_URL`, `CORS_ORIGINS` and `.vscode/mcp.json` in line with the new ports. |
| `src/fund_mcp.bak-<timestamp>/` folders appear | `use_solution.py` and `reset_mcp_skeleton.py` save your previous code there. They are ignored by Git, and you can delete them when you no longer need them. |
| Answers about the data look wrong | Check the facts in the Lab 38 script and the "Built-in stories" table in the use case README. If you regenerated the data with different options, the numbers will differ. |

---

## VS Code Copilot Chat (Lab 37)

Full setup: [01-setup-vscode-byok-azure-openai.md](day3/usecase/contoso-fund-assistant/docs/copilot/01-setup-vscode-byok-azure-openai.md).

| Symptom | Fix |
|---|---|
| **Chat: Manage Language Models** or the **Azure** provider is missing | Update VS Code to the latest version. |
| Your Azure model appears in Ask mode but not in **Agent** mode | In `chatLanguageModels.json`, set `toolCalling` to `true` for the model. |
| Requests fail with a context length error | `maxInputTokens` plus `maxOutputTokens` must not exceed the model's context window. Lower one of them. |
| BYOK options are greyed out on a work account | Your organisation's Copilot Business or Enterprise policy has switched BYOK off. Use a personal profile, or ask your administrator. |
| The `contoso-transactions` MCP server is not listed in Chat | Open the **use case folder** (`day3/usecase/contoso-fund-assistant/`) as the VS Code workspace, not the repository root, because `.vscode/mcp.json` is read from the workspace root. Start the MCP server, then run **MCP: List Servers** and start it there. |
| `#file:docs/...` references do not resolve | Same cause: open the use case folder as the workspace. |
| `/build-mcp-server` is not offered | The prompt file lives in `.github/prompts/` of the use case folder. Open that folder as the workspace. |
| Copilot edits `tests/`, `db/`, `data/` or `pyproject.toml`, or files the step did not name | Reject those edits. The repository rules in `.github/copilot-instructions.md` tell it to change only the files the current step names. Repeat the step and point it at `#file:.github/copilot-instructions.md`. |
| Copilot runs `pip install` | Reject it. The project uses uv: the package should be added with `uv add <package>`. |
| The live build goes wrong and time is short | Run `uv run python scripts/use_solution.py` to continue with the reference solution. To start again, run `uv run python scripts/reset_mcp_skeleton.py`. |

---

## Demo labs and Chatbox

### The demo lab mentions a `lab-guides/` file that I cannot find

The full lab guides are handed out by the trainer and are not stored in this repository. The `lab-demos/` files contain everything you need to paste.

### Chatbox has no temperature or reasoning effort setting

Reasoning models such as `gpt-5.4-mini` do not expose temperature. Use the reasoning effort setting named in the lab's **Settings:** line. If your Chatbox version does not show reasoning effort, skip that setting. The lab still works, but the answers may be slower or shorter.

### Chatbox cannot reach the model

In Chatbox's settings, choose the **Azure OpenAI** provider. Enter the endpoint, key and API version, and use the **deployment** name as the model.

### "Put this text in the system prompt"

In Chatbox, start a new conversation, open its settings and paste that text into the system prompt field. Paste the prompts that follow as normal messages.

---

## Slides and examples

### The `.pptx` file will not open, or is only a few hundred bytes

The download was incomplete. Run `git pull` again. If the file still looks like a text pointer, install Git LFS and run `git lfs pull`.

### A `~$Day1_...pptx` file appeared

PowerPoint creates this lock file while the deck is open. It is ignored by `.gitignore` and disappears when you close the deck.

### `day2/examples/` pages look unstyled

Open `day2/examples/index.html` directly in a modern browser. The pages are self-contained HTML and need no server.

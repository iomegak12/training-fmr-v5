# Troubleshooting

Common problems when you set up and run the labs, and how to fix them. If your problem is not listed, open an issue and include the lab number, the full error text and your operating system. **Remove keys and endpoints before you paste anything.**

## Quick checklist

Check these first:

1. The virtual environment is active: `python -c "import sys; print(sys.prefix)"` prints a path inside `.venv`.
2. The packages are installed: `pip show openai langchain chromadb`.
3. The environment variables are visible to Python: `python -c "import os; print(bool(os.environ.get('AZURE_OPENAI_ENDPOINT')), bool(os.environ.get('AZURE_OPENAI_API_KEY')))"` prints `True True`.
4. You started Jupyter from the same terminal, **after** you set the variables.
5. You ran the **Setup** cell first.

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

### Variables disappear after I close the terminal

`$env:` and `export` only last for the current session. To keep a variable on Windows, run `setx AZURE_OPENAI_ENDPOINT "https://..."` and then open a **new** terminal. On macOS or Linux, add the `export` lines to `~/.bashrc` or `~/.zshrc`. Do this only on a personal machine, never on a shared one.

---

## Installation

### `ModuleNotFoundError: No module named 'openai'` (or `langchain`, `chromadb`)

The kernel is using a different Python from the one you installed packages into.

- Activate `.venv` and run `pip install -r day2/notebooks/requirements.txt` again.
- In Jupyter or VS Code, choose the `.venv` interpreter as the kernel.
- If the kernel does not appear in the list, register it:

  ```bash
  python -m pip install ipykernel
  python -m ipykernel install --user --name training-venv
  ```

### `ModuleNotFoundError: No module named 'langgraph'`

Lab 25 imports `langgraph.checkpoint.memory`. `langchain` 1.x installs `langgraph` as a dependency. If you upgraded or pinned packages by hand, run `pip install -U langchain langgraph`.

### `chromadb` fails to install on Windows

Upgrade pip first with `python -m pip install -U pip`, then install again. If you see a compiler error, use Python 3.11 or 3.12. Very new Python releases may not have prebuilt wheels yet.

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
| `404 Resource not found` / `DeploymentNotFound` | The deployment name does not match | The notebooks use **deployment** names, not model names. Set `AZURE_OPENAI_CHAT_DEPLOYMENT` and `AZURE_OPENAI_EMBEDDING_DEPLOYMENT` to the names in your resource. |
| `404` on every call | Endpoint has the wrong form | Use `https://<resource>.openai.azure.com`, with no path. Day 1 appends `/openai/v1` itself. |
| `429 Too Many Requests` / `RateLimitReached` | The tokens-per-minute quota is used up, which is common when a whole class runs a cell at once | Wait 30 to 60 seconds and run the cell again. Trainers can raise the deployment's TPM quota. |
| `400 Unsupported parameter: 'temperature'` | `temperature` was sent to a reasoning model such as `gpt-5.4-mini` | Remove `temperature`. Use `reasoning_effort="low"`, `"medium"` or `"high"` instead. |
| `400 ... 'messages' must contain the word 'json'` | `response_format={"type": "json_object"}` was used without mentioning JSON in the prompt | Add "Return JSON" to the system or user message. |
| `400 content_filter` / `ResponsePolicyViolation` | Azure's content filter blocked the prompt or the reply | Some security labs discuss vulnerabilities. Rephrase the prompt, or ask the trainer to check the resource's filter settings. |
| `APIConnectionError` / timeouts | Proxy, VPN or firewall | Check your corporate proxy settings (`HTTPS_PROXY`). Try a different network, or ask IT to allow `*.openai.azure.com`. |

---

## Notebooks

### `FileNotFoundError: data/...`

Jupyter was started from the wrong folder. Day 2 notebooks expect `data/` to sit next to them. Run `cd day2/notebooks`, then `jupyter notebook`. In VS Code, open the notebook and make sure the kernel's working directory is the notebook's folder. This is the default setting.

### `NameError: name 'client' is not defined` (or `ask`, `llm`)

You skipped the Setup cell, or the kernel restarted. Run the notebook from the top: *Run → Run All Above Selected Cell*.

### `json.JSONDecodeError` in a chain step (Labs 13 to 15)

The model returned text around the JSON, or returned incomplete JSON. This is a teaching point, which is why the chains include validation gates. Run the cell again. If it keeps failing, check that `json_output=True` is set for that step.

### Results differ from the trainer's screen

This is expected. Reasoning models are not deterministic, and even `temperature=0` does not guarantee identical output. Compare the **structure and quality** of the answers, not the exact words.

### Lab 25 or 26: the agent loops or makes many tool calls

Restart the kernel and run again. If it keeps happening, ask a narrower question. Lab 26's error-handling section shows how tools should return clear messages instead of raising exceptions.

### The Chroma index is empty, or retrieval returns nothing

The index is in memory and is lost when the kernel restarts. Run the indexing cells again before you query.

---

## Demo labs

### The demo lab mentions a `lab-guides/` file that I cannot find

The full lab guides are handed out by the trainer and are not stored in this repository. The `lab-demos/` files contain everything you need to paste.

### My playground has no temperature slider

Reasoning models such as `gpt-5.4-mini` do not expose temperature. Use the reasoning effort setting named in the lab's **Settings:** line.

---

## Slides

### The `.pptx` file will not open, or shows as a Git LFS pointer

Run `git pull` again to get the full file. If the file is only a few hundred bytes, install Git LFS and run `git lfs pull`.

### A `~$Day1_...pptx` file appeared

PowerPoint creates this lock file while the deck is open. It is ignored by `.gitignore` and disappears when you close the deck.

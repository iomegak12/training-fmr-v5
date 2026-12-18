# Security Policy

This repository contains training material: slide decks, prompts, Jupyter notebooks and a Day 3 use case that runs **only on your own machine** (PostgreSQL in Docker, an MCP server, a FastAPI service and a React UI). It is not a hosted service. The main security risks are **leaked credentials**, **real data accidentally committed**, **unsafe tool access by an AI agent** and **vulnerable dependencies**.

## Supported versions

Only the latest commit on `main` is supported. Fixes are not backported.

## Reporting a vulnerability

**Do not open a public issue for a security problem.**

Report it privately through GitHub:

1. Go to the repository's **Security** tab.
2. Select **Report a vulnerability**.
3. Describe the problem, the affected files or labs, and steps to reproduce it.

If private reporting is not available, contact the repository owner, `iomegak12`, through their GitHub profile and ask for a private channel. Do not include exploit details in the first message.

### What to expect

| Step | Target time |
|---|---|
| Acknowledgement of your report | 3 business days |
| Initial assessment | 7 business days |
| Fix or mitigation for confirmed issues | As soon as possible, depending on severity |

We will credit you in the changelog unless you ask us not to.

## Leaked credentials

If you find an Azure OpenAI key, endpoint, connection string or token anywhere in this repository, including its Git history or notebook outputs:

1. Report it privately as described above. Do not use the credential.
2. Maintainers will **revoke and rotate the key first**, then remove it from the repository. Deleting a file does not remove it from Git history, so rotation is the real fix.

If you committed your own key by mistake, rotate it in the Azure portal straight away (*Resource → Keys and Endpoint → Regenerate*), then tell the maintainers. The most common cause is committing `day3/usecase/contoso-fund-assistant/.env`. It is ignored by `.gitignore`, so never force-add it with `git add -f`.

### Demo database passwords

`docker-compose.yml`, `db/init/03_readonly_role.sql` and `.env.example` contain the passwords `fundadmin_pw` and `mcp_reader_pw`. These are **intentional, published demo values** for a local database of fictional data, and are not a vulnerability. Never reuse them, and never expose port 5433 beyond `localhost`.

## Real or sensitive data

All data in this repository must be synthetic or fictional, including the use case's generated investors, folios and transactions. If you find anything that looks like real client code, production logs, personal data or internal documents, report it privately so that it can be removed and purged from history.

## Scope

**In scope**

- Secrets or credentials in files, history or notebook outputs (other than the demo database passwords above)
- Real personal or client data in sample material
- Ways to make the use case's MCP server **change data** or read outside the `fundsdb` tables, for example by bypassing `sql_guard.validate_readonly_sql` or the read-only `mcp_reader` role
- Ways to make the agent, API or MCP server run commands or read files on the host
- Default settings that expose a service beyond `localhost`
- Notebook or use case code that executes untrusted input unsafely or exfiltrates data
- Known vulnerabilities in the dependencies pinned in `requirements.txt`, `uv.lock` or `frontend/package-lock.json`

**Out of scope**

- Model output that is inaccurate, biased or "jailbroken" during a lab. Prompt behaviour is a teaching topic here. Open a normal issue if a lab gives misleading guidance.
- Prompt injection that only changes the **wording** of an answer, with no data change, data leak or code execution. Labs 33 and 35 demonstrate this on purpose.
- Vulnerabilities that are **intentionally** included in sample code for review exercises. Examples are the SQL injection and card data logging in Labs 1 and 7, and the issues in `day3/notebooks/data/workspace/code/` and its `advisories.json` used by Labs 27 and 31. These are synthetic and part of the curriculum.
- Problems in Azure OpenAI, VS Code, GitHub Copilot, LangChain, MCP, Chroma, PostgreSQL or Docker themselves. Report those to the vendor.

## Security design of the Day 3 use case

The MCP server lets an LLM run SQL, so it uses defence in depth:

1. **Read-only login.** It connects as `mcp_reader`, which has `SELECT` only, `default_transaction_read_only = on` and a 5 second `statement_timeout`.
2. **SQL guard.** `validate_readonly_sql` accepts a single `SELECT` or `WITH` statement with no comments, blocks data-changing and dangerous keywords and functions, and caps the result at 200 rows.
3. **Local binding.** The MCP server and the API listen on `127.0.0.1` by default, and the API allows only the origins listed in `CORS_ORIGINS`.

A report that defeats any one of these layers is welcome, even if the others still hold.

## Safe use guidance for learners

- Keep keys in environment variables or `.env`. Never paste them into a notebook, a prompt, Chatbox's shared settings or a Copilot chat.
- Never paste real client code, credentials or personal data into a model, even during practice.
- Clear notebook outputs before you commit (see [CONTRIBUTING.md](CONTRIBUTING.md)).
- Treat model output as untrusted. Review code that Copilot or a notebook generates before you run or commit it, especially in agent mode.
- Only connect VS Code Chat to MCP servers you trust. The `contoso-transactions` server in `.vscode/mcp.json` points at your own `localhost`.

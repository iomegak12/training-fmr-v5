# Security Policy

This repository contains training material: slide decks, prompts and Jupyter notebooks. It does not ship a deployed service. The main security risks are **leaked credentials**, **real data accidentally committed** and **vulnerable dependencies**.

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

If you find an API key, endpoint, connection string or token anywhere in this repository, including its Git history or notebook outputs:

1. Report it privately as described above. Do not use the credential.
2. Maintainers will **revoke and rotate the key first**, then remove it from the repository. Deleting a file does not remove it from Git history, so rotation is the real fix.

If you committed your own key by mistake, rotate it in the Azure portal straight away (*Resource → Keys and Endpoint → Regenerate*), then tell the maintainers.

## Real or sensitive data

All data in this repository must be synthetic or fictional. If you find anything that looks like real client code, production logs, personal data or internal documents, report it privately so that it can be removed and purged from history.

## Scope

**In scope**

- Secrets or credentials in files, history or notebook outputs
- Real personal or client data in sample material
- Notebook code that could execute untrusted input unsafely or exfiltrate data
- Known vulnerabilities in the pinned dependencies in `requirements.txt`

**Out of scope**

- Model output that is inaccurate, biased or "jailbroken" during a lab. Prompt behaviour is a teaching topic here. Open a normal issue if a lab gives misleading guidance.
- Vulnerabilities that are **intentionally** included in sample code for review exercises, such as the SQL injection and secrets logging in the Lab 1 and Lab 7 code. These are synthetic and part of the curriculum.
- Problems in Azure OpenAI, OpenAI, LangChain or Chroma themselves. Report those to the vendor.

## Safe use guidance for learners

- Keep keys in environment variables. Never paste them into a notebook, a prompt or a chat playground.
- Never paste real client code, credentials or personal data into a model, even during practice.
- Clear notebook outputs before you commit (see [CONTRIBUTING.md](CONTRIBUTING.md)).
- Treat model output as untrusted. Review generated code before you run it.

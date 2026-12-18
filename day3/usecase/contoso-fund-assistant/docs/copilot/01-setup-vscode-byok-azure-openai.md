# Set up VS Code Chat with your Azure OpenAI key (bring your own key)

VS Code Chat can use your own Azure OpenAI deployment. Since 2026 this works **without a GitHub Copilot plan and without signing in to GitHub** ([VS Code docs](https://code.visualstudio.com/docs/agent-customization/model-providers), [VS Code blog, June 2026](https://code.visualstudio.com/blogs/2026/06/18/byok-vscode)). Usage is billed to your Azure subscription.

Do this **the day before** the session, and run one small agent-mode prompt to prove it works.

## What works and what doesn't with a BYOK model

| Works | Doesn't (needs a Copilot plan) |
|---|---|
| Chat, agent mode, tool calling, prompt files, `.github/copilot-instructions.md`, MCP servers | Inline code completions, semantic code search and other embedding-based features |

On a company GitHub account with Copilot Business or Enterprise, an administrator can switch BYOK off by policy. The trainer demo uses a personal setup.

## Steps

1. Update VS Code to the latest version.
2. In the Azure portal (or Azure AI Foundry), note:
   - the endpoint, for example `https://<resource>.openai.azure.com`
   - the API key
   - the chat deployment name: `gpt-5.4-mini` (and `gpt-6.3-astra` for the optional showcase run)
3. In VS Code, open the Command Palette (`Ctrl+Shift+P`) and run **Chat: Manage Language Models**.
4. Select **Add Models** and choose **Azure**.
5. Enter a group name, for example `Contoso Azure`, then the endpoint, deployment name and API key when asked.
6. If VS Code opens `chatLanguageModels.json`, check the model entry:
   - `id`: the deployment name (`gpt-5.4-mini`)
   - `name`: the label you want in the picker
   - `url`: your endpoint
   - `toolCalling`: **true** (otherwise the model is hidden from agent mode)
   - `maxInputTokens` and `maxOutputTokens`: they must add up to no more than the model's context window
7. Open the Chat view, choose **Agent** and pick your Azure model in the model picker.
8. If you are not signed in to GitHub, set your Azure model as the chat utility model as well (used for chat titles and commit messages), when VS Code asks.

## Smoke test (1 minute)

Open this repository in VS Code and send, in agent mode:

```text
List the files in src/fund_mcp and tell me in one sentence what docs/copilot/02-mcp-server-implementation-plan.md asks you to build. Do not change any files.
```

You should see the agent read the files (tool calls in the chat) and answer. If the model does not appear in agent mode, `toolCalling` is not set to true.

## Keep token use low during the live build

- The plan and prompts are written in advance. Do not ask Copilot to design anything.
- Run one step per chat request, and start a **new chat** when you move to the next file if the chat gets long.
- Attach only the files a step needs (`#file:`), not the whole repository.
- Let the tests decide whether a step is done.

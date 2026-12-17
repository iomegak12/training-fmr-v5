# Day 2 notebooks

| Lab | Notebook | What it shows |
|---|---|---|
| 24 | `lab-24-rag-essentials.ipynb` | RAG step by step with the OpenAI SDK (Azure client) and Chroma: load, chunk, embed, store, retrieve, grounded answer, metadata filters |
| 25 | `lab-25-langchain-agents-rag.ipynb` | The same pipeline in LangChain, a fixed RAG chain vs an agent that uses retrieval as a tool, and multi-turn memory |
| 26 | `lab-26-langchain-agents-tools.ipynb` | An agent with deterministic Python tools (NAV lookup, exit load, SIP calculators), error handling and structured output |

## Setup

1. Python 3.11 or later.
2. From this folder: `pip install -r requirements.txt`
3. Set environment variables (values from your trainer). Never type a key into a notebook.

   | Variable | Required | Default |
   |---|---|---|
   | `AZURE_OPENAI_ENDPOINT` | yes | |
   | `AZURE_OPENAI_API_KEY` | yes | |
   | `AZURE_OPENAI_API_VERSION` | no | `2025-04-01-preview` |
   | `AZURE_OPENAI_CHAT_DEPLOYMENT` | no | `gpt-5.4-mini` |
   | `AZURE_OPENAI_EMBEDDING_DEPLOYMENT` | no | `text-embedding-3-small` |

   Windows PowerShell: `$env:AZURE_OPENAI_ENDPOINT="https://<resource>.openai.azure.com"`  
   macOS/Linux: `export AZURE_OPENAI_ENDPOINT="https://<resource>.openai.azure.com"`

4. Start Jupyter **from this folder** (`jupyter notebook`), so that `data/` sits next to the notebooks.
5. Run the Setup cell first. It stops with a clear message if a variable is missing, and runs one small smoke test call.

## Notes

- `gpt-5.4-mini` is a reasoning model. It does not accept `temperature`, so the notebooks never set it. They set `reasoning_effort="low"` for speed.
- Chroma runs in memory. Nothing is written to disk, and each notebook builds its own index in a few seconds.
- The knowledge base in `data/` is a set of static, fictional Contoso Mutual Fund documents. See `data/README.md`.

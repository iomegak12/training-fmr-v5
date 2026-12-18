"""Settings and Azure OpenAI clients. All values come from environment variables or the .env file."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

AZURE_OPENAI_ENDPOINT = os.environ.get("AZURE_OPENAI_ENDPOINT", "")
AZURE_OPENAI_API_KEY = os.environ.get("AZURE_OPENAI_API_KEY", "")
AZURE_OPENAI_API_VERSION = os.environ.get("AZURE_OPENAI_API_VERSION", "2025-04-01-preview")
CHAT_DEPLOYMENT = os.environ.get("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-5.4-mini")
# Set to "" for a non-reasoning deployment that does not accept reasoning_effort.
REASONING_EFFORT = os.environ.get("AZURE_OPENAI_REASONING_EFFORT", "low")
EMBEDDING_DEPLOYMENT = os.environ.get("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small")

MCP_SERVER_URL = os.environ.get("MCP_SERVER_URL", "http://127.0.0.1:8001/mcp")
GUIDES_DIR = ROOT / "data" / "product-guides"
CHROMA_DIR = Path(os.environ.get("CHROMA_DIR", ROOT / ".chroma"))
CHROMA_COLLECTION = "product_guides"

API_HOST = os.environ.get("API_HOST", "127.0.0.1")
API_PORT = int(os.environ.get("API_PORT", "8000"))
CORS_ORIGINS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]


def require_azure() -> None:
    if not AZURE_OPENAI_ENDPOINT or not AZURE_OPENAI_API_KEY:
        raise RuntimeError(
            "Set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY in the .env file (copy .env.example) "
            "or as environment variables."
        )


@lru_cache(maxsize=4)
def get_llm(deployment: str | None = None):
    """Chat model on Azure OpenAI. gpt-5.4-mini is a reasoning model, so no temperature is set."""
    from langchain_openai import AzureChatOpenAI

    require_azure()
    kwargs = {}
    if REASONING_EFFORT:
        kwargs["reasoning_effort"] = REASONING_EFFORT
    return AzureChatOpenAI(
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        api_key=AZURE_OPENAI_API_KEY,
        api_version=AZURE_OPENAI_API_VERSION,
        azure_deployment=deployment or CHAT_DEPLOYMENT,
        max_retries=2,
        **kwargs,
    )


@lru_cache(maxsize=1)
def get_embeddings():
    from langchain_openai import AzureOpenAIEmbeddings

    require_azure()
    return AzureOpenAIEmbeddings(
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        api_key=AZURE_OPENAI_API_KEY,
        api_version=AZURE_OPENAI_API_VERSION,
        azure_deployment=EMBEDDING_DEPLOYMENT,
        check_embedding_ctx_length=False,  # avoids downloading a tokenizer file; our chunks are small
    )

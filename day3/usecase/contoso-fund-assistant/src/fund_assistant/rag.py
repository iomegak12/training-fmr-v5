"""RAG over the hand-written product guides in data/product-guides (Chroma, persisted in .chroma/)."""

from __future__ import annotations

import re
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.tools import tool
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from .config import CHROMA_COLLECTION, CHROMA_DIR, GUIDES_DIR, get_embeddings

SCHEME_IN_FILENAME = {"bluechip": "CBEF", "short-duration": "CSDF", "balanced": "CBAF", "elss": "CTSF"}


def load_guides(folder: Path = GUIDES_DIR) -> list[Document]:
    """Split each guide by its Markdown headings, then into ~900-character chunks.
    Each chunk keeps its source file, guide title, section and scheme code as metadata,
    and starts with 'Guide title > Section' so the chunk makes sense on its own."""
    header_splitter = MarkdownHeaderTextSplitter([("#", "title"), ("##", "section")], strip_headers=True)
    size_splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=120)
    chunks: list[Document] = []
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        scheme = next((code for key, code in SCHEME_IN_FILENAME.items() if key in path.name), "ALL")
        version = re.search(r"Version ([0-9.]+)", text)
        for part in header_splitter.split_text(text):
            title = part.metadata.get("title", path.stem)
            section = part.metadata.get("section", "Overview")
            for piece in size_splitter.split_text(part.page_content):
                chunks.append(Document(
                    page_content=f"{title} > {section}\n{piece}",
                    metadata={"source": path.name, "title": title, "section": section, "scheme_code": scheme,
                              "version": version.group(1) if version else ""},
                ))
    return chunks


def get_vector_store():
    from langchain_chroma import Chroma

    return Chroma(collection_name=CHROMA_COLLECTION, embedding_function=get_embeddings(),
                  persist_directory=str(CHROMA_DIR))


def build_index(reset: bool = True) -> int:
    """(Re)build the Chroma index from the guides. Returns the number of chunks indexed."""
    store = get_vector_store()
    if reset:
        store.reset_collection()
    docs = load_guides()
    ids = [f"{d.metadata['source']}#{i}" for i, d in enumerate(docs)]
    store.add_documents(docs, ids=ids)
    return len(docs)


def index_size() -> int:
    try:
        return get_vector_store()._collection.count()
    except Exception:
        return 0


def search_guides(query: str, k: int = 4, scheme_code: str = "") -> list[Document]:
    store = get_vector_store()
    flt = {"scheme_code": {"$in": [scheme_code.upper(), "ALL"]}} if scheme_code else None
    return store.similarity_search(query, k=k, filter=flt)


@tool
def search_product_guides(query: str, scheme_code: str = "") -> str:
    """Search the Contoso product guides for rules, definitions and explanations: exit loads, lock-in,
    cut-off, SIP and mandate rules, sponsor banks, what a transaction status or failure reason means,
    payout timelines and how to explain them. Optional scheme_code (CBEF, CSDF, CBAF, CTSF) narrows the search.
    Returns numbered passages with their source; cite them as [source > section]."""
    docs = search_guides(query, k=4, scheme_code=scheme_code)
    if not docs:
        return "NOT FOUND: no product guide passage matched. Say that the guides do not cover this."
    return "\n\n".join(
        f"[{i}] source: {d.metadata['source']} > {d.metadata['section']} (v{d.metadata['version']})\n{d.page_content}"
        for i, d in enumerate(docs, start=1)
    )

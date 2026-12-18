"""Build the Chroma vector index of the product guides (data/product-guides -> .chroma/).

    uv run python scripts/build_index.py

Run it again whenever a guide changes. Needs the Azure OpenAI embedding deployment.
"""

from fund_assistant.rag import build_index, load_guides

if __name__ == "__main__":
    docs = load_guides()
    print(f"{len(docs)} chunks from {len({d.metadata['source'] for d in docs})} guides")
    print(f"Indexed {build_index(reset=True)} chunks into .chroma/")

"""Load everything in ./knowledge, chunk it by file type, embed and store in Qdrant.

Run:  python ingest.py
Stop the web server first if you use the local ./qdrant_data store.
"""
import hashlib
import uuid

from langchain_text_splitters import (
    Language,
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

from app import rag
from app.loaders import load_all

general = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=120, add_start_index=True)
python_splitter = RecursiveCharacterTextSplitter.from_language(
    Language.PYTHON, chunk_size=900, chunk_overlap=100, add_start_index=True
)
md_headers = MarkdownHeaderTextSplitter(
    headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")]
)


def chunk_id(chunk) -> str:
    digest = hashlib.sha1(chunk.page_content.encode("utf-8")).hexdigest()
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{chunk.metadata['filename']}|{digest}"))


def split(docs):
    chunks = []
    for d in docs:
        kind = d.metadata["doc_type"]
        if kind == "md":
            sections = md_headers.split_text(d.page_content)
            for s in sections:
                s.metadata.update({k: v for k, v in d.metadata.items()})
            chunks += general.split_documents(sections)
        elif kind == "py":
            chunks += python_splitter.split_documents([d])
        elif kind in {"csv", "json"}:
            chunks.append(d)  # already one record per Document
        else:
            chunks += general.split_documents([d])
    return chunks


def main():
    docs = load_all()
    if not docs:
        raise SystemExit("Nothing to ingest: put files in ./knowledge")
    chunks = split(docs)
    # Identical chunks in the same file would collide on ID; dedupe them
    unique = {chunk_id(c): c for c in chunks}
    client = rag.get_client()
    store = rag.get_vector_store(client)
    store.add_documents(list(unique.values()), ids=list(unique.keys()))
    print(f"Stored {len(unique)} chunks. Total points: {client.count(rag.COLLECTION).count}")
    client.close()


if __name__ == "__main__":
    main()

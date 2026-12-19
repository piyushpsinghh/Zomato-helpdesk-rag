"""One loader per file type found in ./knowledge. No API key needed to import this."""
import json
from pathlib import Path

from langchain_community.document_loaders import (
    CSVLoader,
    Docx2txtLoader,
    PyMuPDFLoader,
    TextLoader,
)
from langchain_core.documents import Document


def load_pdf(path: Path):
    docs = PyMuPDFLoader(str(path)).load()
    if sum(len(d.page_content.strip()) for d in docs) > 50:
        return docs
    # Scanned PDF: no text layer, so fall back to OCR (needs tesseract + poppler installed)
    print(f"  {path.name} has no text layer, trying OCR...")
    try:
        from langchain_community.document_loaders import UnstructuredPDFLoader
        return UnstructuredPDFLoader(str(path), mode="elements", strategy="ocr_only").load()
    except Exception as exc:
        print(f"  OCR failed for {path.name}, skipping ({exc}). See README for OCR setup.")
        return []


def load_json(path: Path):
    """One Document per record, so a plan/price lookup retrieves just that record."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        lists = [v for v in data.values() if isinstance(v, list) and v and isinstance(v[0], dict)]
        records = lists[0] if len(lists) == 1 else [data]
    elif isinstance(data, list):
        records = data
    else:
        records = [data]
    return [Document(page_content=json.dumps(r, indent=2, ensure_ascii=False)) for r in records]


def load_html(path: Path):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    text = "\n".join(line.strip() for line in soup.get_text("\n").splitlines() if line.strip())
    return [Document(page_content=text)]


LOADERS = {
    ".pdf": load_pdf,
    ".docx": lambda p: Docx2txtLoader(str(p)).load(),
    ".csv": lambda p: CSVLoader(str(p), encoding="utf-8").load(),   # one Document per row
    ".json": load_json,
    ".html": load_html,
    ".md": lambda p: TextLoader(str(p), encoding="utf-8").load(),
    ".txt": lambda p: TextLoader(str(p), encoding="utf-8").load(),
    ".py": lambda p: TextLoader(str(p), encoding="utf-8").load(),
}


def load_all(root: Path = Path("knowledge")):
    docs = []
    for path in sorted(root.rglob("*")):
        loader = LOADERS.get(path.suffix.lower())
        if not path.is_file() or loader is None:
            continue
        loaded = loader(path)
        for d in loaded:
            d.metadata["filename"] = path.name
            d.metadata["area"] = path.parent.name
            d.metadata["doc_type"] = path.suffix.lower().lstrip(".")
        docs.extend(loaded)
        print(f"Loaded {path} -> {len(loaded)} document(s)")
    return docs

"""RAG core: load documents, split them into chunks, index them in ChromaDB, answer with sources."""
import os
import re
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from openai import OpenAI
from pypdf import PdfReader

load_dotenv()

DB_DIR = Path(__file__).parent / "chroma_db"
COLLECTION = "docs"
MODEL = os.getenv("MODEL", "gpt-4o-mini")
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-3-small")

client = OpenAI(base_url=os.getenv("OPENAI_BASE_URL") or None)


# ---------- Loading and chunking ----------

def load_file(path: Path) -> list[tuple[str, str]]:
    """Return a list of (text, source_label) for one file. PDFs are split per page."""
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        return [(page.extract_text() or "", f"{path.name} · p.{i + 1}") for i, page in enumerate(reader.pages)]
    return [(path.read_text(encoding="utf-8", errors="ignore"), path.name)]


def chunk_text(text: str, size: int = 900, overlap: int = 150) -> list[str]:
    """Split text into overlapping chunks, cutting on paragraph or sentence boundaries when possible."""
    text = " ".join(text.split())
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            cut = max(text.rfind(". ", start, end), text.rfind("\n", start, end))
            if cut > start + size // 2:
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = end - overlap
    return [c for c in chunks if c]


# ---------- Embeddings and index ----------

def embed(texts: list[str]) -> list[list[float]]:
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    return [d.embedding for d in resp.data]


def get_collection():
    db = chromadb.PersistentClient(path=str(DB_DIR))
    return db.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})


def index_files(paths: list[Path]) -> int:
    """Index files into ChromaDB. Re-indexing a file replaces its old chunks. Returns the number of chunks added."""
    col = get_collection()
    total = 0
    for path in paths:
        col.delete(where={"file": path.name})
        ids, docs, metas = [], [], []
        for text, source in load_file(path):
            for j, chunk in enumerate(chunk_text(text)):
                ids.append(f"{source}#{j}")
                docs.append(chunk)
                metas.append({"source": source, "file": path.name})
        for i in range(0, len(docs), 64):  # embed in batches
            col.add(ids=ids[i:i + 64], documents=docs[i:i + 64],
                    metadatas=metas[i:i + 64], embeddings=embed(docs[i:i + 64]))
        total += len(docs)
    return total


# ---------- Answering ----------

SYSTEM = """You are a helpful assistant that answers ONLY from the numbered context passages.
- Reply in the exact language and script of the question. If the question is in Moroccan Darija
  written in Latin letters, reply in Darija in Latin letters (no French sentences).
- After each fact, cite the passage number in square brackets, like [1] or [2]. Use only numbers
  that appear in the context. Never write file names or page numbers yourself.
- If the context does not contain the answer, reply with exactly one word: NOT_FOUND"""

NOT_FOUND_REPLY = ("I couldn't find this in the documents. "
                   "Please contact the team and they'll be happy to help.")


def retrieve(question: str, k: int = 5) -> list[dict]:
    col = get_collection()
    if col.count() == 0:
        return []
    res = col.query(query_embeddings=embed([question]), n_results=min(k, col.count()))
    return [{"text": d, "source": m["source"]} for d, m in zip(res["documents"][0], res["metadatas"][0])]


def answer(question: str, history: list[dict] | None = None) -> tuple[str, list[str]]:
    """Return the answer and the list of sources it actually cited (empty if it cited none)."""
    hits = retrieve(question)
    if not hits:
        return "No documents are indexed yet. Upload some files first.", []
    context = "\n\n".join(f"[{i + 1}]\n{h['text']}" for i, h in enumerate(hits))
    messages = [{"role": "system", "content": SYSTEM}]
    messages += (history or [])[-6:]
    messages.append({"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"})
    resp = client.chat.completions.create(model=MODEL, messages=messages, temperature=0.1)
    text = resp.choices[0].message.content
    # Small local models sometimes paraphrase the "not found" rule instead of following it
    refusal = re.search(r"don'?t know|do not know|not (?:found|mentioned|in the (?:context|documents?))", text, re.I)
    if "NOT_FOUND" in text or (refusal and len(text) < 200):
        return NOT_FOUND_REPLY, []

    # Keep only the passages the model really cited, and show their real file/page labels
    cited = [int(n) for n in re.findall(r"\[(\d+)\]", text) if 0 < int(n) <= len(hits)]
    sources = [f"[{n}] {hits[n - 1]['source']}" for n in dict.fromkeys(cited)]
    text = re.sub(r"\s*\[(?!\d+\])[^\]\n]{1,80}\]", "", text).strip()  # drop any invented [label]
    return text, sources

# 1 — RAG chatbot: chat with your documents

Upload PDFs or text files, ask questions, get answers **only from those documents, with sources**
(file + page). This is the demo for the gig *"I will build a custom AI chatbot trained on your documents with RAG"*.

## Run it
```
cd 1-rag-chatbot
python -m venv .venv
.venv\Scripts\activate          (Windows)   |   source .venv/bin/activate   (Mac/Linux)
pip install -r requirements.txt
copy .env.example .env          then put your API key in .env
streamlit run app.py
```
Open http://localhost:8501, upload files in the sidebar, click **Index documents**, then chat.

> With Ollama: set `OPENAI_BASE_URL=http://localhost:11434/v1`, `MODEL=llama3.1` and
> `EMBED_MODEL=nomic-embed-text` (run `ollama pull nomic-embed-text` first).

## How it works
- `rag.py` — loads files (PDFs page by page), cuts them into overlapping chunks, embeds them and stores
  them in ChromaDB (`chroma_db/`). For a question it retrieves the 5 closest chunks and asks the LLM to
  answer only from them, citing `[file · page]`.
- `app.py` — Streamlit chat UI with upload and indexing.

## Finish it (to make it portfolio-ready)
- [ ] Put 2–3 realistic sample docs in `data/` (e.g. a fake company's FAQ, terms, pricing) for the demo
- [ ] Add a "website URL" loader (requests + BeautifulSoup) so it can index a site too
- [ ] Show the source chunks in an expander under each answer
- [ ] Add a simple embeddable chat widget (FastAPI endpoint + a small JS snippet) — this is what the Standard package sells
- [ ] Deploy on Streamlit Community Cloud or a small VPS and put the link in the README
- [ ] Record the demo: upload → ask 3 questions (one in French, one with no answer in the docs) → show sources

# 💬 RAG Document Chatbot

**Chat with your PDFs and documents. Every answer comes only from your files, with the exact source and page.**
Runs 100% locally with [Ollama](https://ollama.com) (your documents never leave your computer), or with OpenAI.

<!-- Replace with your demo video and screenshot -->
> 🎥 **Demo video:** _coming soon_
>
> ![Screenshot](docs/screenshot.png)

---

## ✨ Features

- **Answers grounded in your documents**: no made-up information. If the answer isn't in the files, the bot says so.
- **Sources you can check**: each answer links to the file and page it came from, e.g. `nimbus-cloud-handbook.pdf · p.3`.
- **Private by design**: works fully offline with local models (Llama, Qwen, Mistral) through Ollama.
- **Multilingual**: replies in the language of the question (English, French, Arabic…).
- **Simple to use**: upload PDF, TXT or Markdown files, click *Index documents*, start chatting.

## 🧠 How it works

```
 Documents ──► split into chunks ──► embeddings ──► ChromaDB (vector store)
                                                          │
 Question ──► embedding ──► top 5 similar chunks ◄────────┘
                                   │
                                   ▼
                     LLM answers ONLY from those chunks
                                   │
                                   ▼
                   Answer + cited sources (file · page)
```

1. **Indexing**: PDFs are read page by page, split into overlapping chunks, turned into embeddings and stored in ChromaDB.
2. **Retrieval**: the question is embedded and the 5 most relevant chunks are retrieved.
3. **Generation**: the LLM gets numbered passages and must cite them as `[1]`, `[2]`. The app maps each number back to its real file and page, so sources can't be invented.

## 🚀 Quick start

### Option A: 100% local and free (Ollama)

```bash
# 1. Install Ollama from https://ollama.com, then download the models
ollama pull qwen2.5:7b          # or llama3.2 for lighter PCs
ollama pull nomic-embed-text

# 2. Set up the project
git clone https://github.com/isabiressaad/rag-document-chatbot.git
cd rag-document-chatbot
python -m venv .venv
.venv\Scripts\activate          # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

Create a `.env` file:

```env
OPENAI_API_KEY=ollama
OPENAI_BASE_URL=http://localhost:11434/v1
MODEL=qwen2.5:7b
EMBED_MODEL=nomic-embed-text
```

### Option B: OpenAI

```env
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL=gpt-4o-mini
EMBED_MODEL=text-embedding-3-small
```

### Run

```bash
streamlit run app.py
```

Open http://localhost:8501, upload `data/nimbus-cloud-handbook.pdf`, click **Index documents** and try:

| Question | What it shows |
|---|---|
| *Can I get a refund on an annual plan?* | Precise answer with source **p.3** |
| *Which plan includes SSO and audit logs?* | Reads a pricing table (**p.2**) |
| *Where is my data stored?* | Security & GDPR details (**p.4**) |
| *Do you integrate with Salesforce?* | Not in the docs → says it couldn't find it, no invented answer |

> If you change the embedding model, delete the `chroma_db/` folder and index your documents again.

## 📁 Project structure

```
rag-document-chatbot/
├── app.py              # Streamlit chat UI (upload, index, chat, sources)
├── rag.py              # Loading, chunking, embeddings, retrieval, answering with citations
├── data/
│   ├── nimbus-cloud-handbook.pdf   # Demo document (fictional company)
│   └── sample-faq.md
├── requirements.txt
└── .env.example
```

## 🛠️ Tech stack

Python · Streamlit · ChromaDB · OpenAI-compatible API (OpenAI or Ollama) · pypdf

## 🗺️ Roadmap

- [ ] Index a website from its URL
- [ ] Show the source passage under each answer
- [ ] Embeddable chat widget for any website (FastAPI + JavaScript snippet)
- [ ] WhatsApp and Telegram integration
- [ ] Docker image for one-command deployment

## 👋 About

Built by **Sabir Essaad**, AI & Automation Engineer (Engineering degree in Computer Science & Networks + Master's in AI).
I build custom AI chatbots, AI agents and automations for businesses.

- 🌐 Portfolio: [sabiressaad.com](https://www.sabiressaad.com)
- 💼 Hire me on Fiverr: [Custom AI chatbot trained on your documents](https://www.fiverr.com/sabiressaad/build-a-custom-ai-chatbot-trained-on-your-documents-with-rag)
- 🔗 LinkedIn: [linkedin.com/in/sabiressaad](https://www.linkedin.com/in/sabiressaad)

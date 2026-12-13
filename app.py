"""Streamlit UI: upload documents, then chat with them. Run with: streamlit run app.py"""
from pathlib import Path

import streamlit as st

from rag import answer, get_collection, index_files

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="Chat with your docs", page_icon="💬")
st.title("💬 Chat with your documents")
st.caption("Answers come only from your files, with sources.")

with st.sidebar:
    st.header("Documents")
    files = st.file_uploader("PDF, TXT or MD", type=["pdf", "txt", "md"], accept_multiple_files=True)
    if files and st.button("Index documents", type="primary"):
        paths = []
        for f in files:
            p = DATA_DIR / f.name
            p.write_bytes(f.getbuffer())
            paths.append(p)
        with st.spinner("Indexing..."):
            n = index_files(paths)
        st.success(f"Indexed {n} chunks from {len(paths)} file(s).")
    st.metric("Chunks in the index", get_collection().count())

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("sources"):
            st.caption("Sources: " + " · ".join(m["sources"]))

if question := st.chat_input("Ask a question about your documents"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages[:-1]]
            reply, sources = answer(question, history)
        st.markdown(reply)
        if sources:
            st.caption("Sources: " + " · ".join(sources))
    st.session_state.messages.append({"role": "assistant", "content": reply, "sources": sources})

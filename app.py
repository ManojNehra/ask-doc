import streamlit as st
import os
from pathlib import Path
from src.load_documents import load_and_split
from src.embed_store import embed_and_store
from src.ask import ask_question

DATA_DIR = Path("docs")
VECTORSTORE_DIR = Path("vectorstore")

DATA_DIR.mkdir(parents=True, exist_ok=True)
VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="AskDoc", layout="wide")
st.title("📚 AskDoc: Ask Questions from Your Documents")

# --- Helper Functions ---
def list_kbs():
    return sorted([f.name for f in DATA_DIR.iterdir() if f.is_dir()])

def create_kb(kb_name):
    (DATA_DIR / kb_name).mkdir(parents=True, exist_ok=True)
    (VECTORSTORE_DIR / kb_name).mkdir(parents=True, exist_ok=True)

def delete_doc_from_kb(kb_name, doc_name):
    path = DATA_DIR / kb_name / doc_name
    if path.exists():
        path.unlink()

def refresh_vectorstore(selected_kb: str):
    docs_path = f"{DATA_DIR}/{selected_kb}"

    all_documents = []
    for file_name in os.listdir(docs_path):
        file_path = os.path.join(docs_path, file_name)
        if os.path.isfile(file_path):
            chunks = load_and_split(file_path)
            # Ensure file_name is added as metadata
            for chunk in chunks:
                chunk.metadata["source"] = file_name
            all_documents.extend(chunks)

    embed_and_store(all_documents, "vectorstore", selected_kb)

# --- Sidebar: KB Management ---
st.sidebar.header("🔧 Knowledge Base Settings")
kbs = list_kbs()
selected_kb = st.sidebar.selectbox("Select Knowledge Base", ["<None>"] + kbs)

new_kb = st.sidebar.text_input("Create New KB")
if st.sidebar.button("Create"):
    if new_kb.strip():
        create_kb(new_kb.strip())
        st.rerun()

# --- Upload Docs & Ask ---
if selected_kb != "<None>":
    st.subheader(f"📁 Documents in KB: `{selected_kb}`")

    uploaded_files = st.file_uploader("Upload documents", type=["pdf", "txt", "docx"], accept_multiple_files=True)
    if st.button("Upload & Embed"):
        for file in uploaded_files:
            file_path = DATA_DIR / selected_kb / file.name
            with open(file_path, "wb") as f:
                f.write(file.read())
        refresh_vectorstore(selected_kb)
        st.success("Documents uploaded and embedded!")

    # --- List & delete existing docs ---
    st.markdown("### 🗂 Existing Documents")
    existing_docs = os.listdir(DATA_DIR / selected_kb)
    for doc in existing_docs:
        col1, col2 = st.columns([6, 1])
        col1.markdown(f"- {doc}")
        if col2.button("❌", key=doc):
            delete_doc_from_kb(selected_kb, doc)
            refresh_vectorstore(selected_kb)
            st.rerun()

    # --- Ask a Question ---
    st.markdown("---")
    st.subheader("💬 Ask a Question")

    # Initialize session state
    if "user_question" not in st.session_state:
        st.session_state.user_question = ""
    if "last_answer" not in st.session_state:
        st.session_state.last_answer = None

    def submit_question():
        question = st.session_state.user_question
        model_name = st.session_state.selected_model

        with st.spinner("Thinking..."):
            st.session_state.last_answer = ask_question(question, selected_kb, model_name)

        # Clear input box by resetting state
        st.session_state.user_question = ""

    st.text_input("Type your question here:", key="user_question", on_change=submit_question)

    st.selectbox("Choose Model", ["ollama:phi3:mini", "gemini"], index=0, key="selected_model")

    # Show the answer if available
    if st.session_state.last_answer:
        st.markdown("### ✅ Answer")
        st.write(st.session_state.last_answer)
else:
    st.info("Select or create a Knowledge Base to get started.")
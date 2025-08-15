import os
import pickle
from typing import List
from dotenv import load_dotenv

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

load_dotenv()

def clean_document_text(text: str) -> str:
    import re
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\u200b", "", text)
    return text.strip()

def embed_and_store(documents: List[Document],
                    index_dir: str = "vectorstore",
                    index_name: str = "test",
                    chunk_size: int = 800,
                    chunk_overlap: int = 100,
                    save_metadata: bool = True) -> None:
    
    os.makedirs(index_dir, exist_ok=True)
    save_path = os.path.join(index_dir, index_name)

    # ✅ Clean document contents before chunking
    for doc in documents:
        doc.page_content = clean_document_text(doc.page_content)

    # 🔁 Split into overlapping chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size,
                                              chunk_overlap=chunk_overlap,
                                              separators=["\n\n", "\n", ".", " ", ""])
    chunks = splitter.split_documents(documents)
    print(f"✅ Split into {len(chunks)} chunks")

    # 💡 Add basic metadata if not present
    for i, chunk in enumerate(chunks):
        if "source" not in chunk.metadata:
            chunk.metadata["source"] = f"chunk_{i}"

    # 🤖 Load embedding model
    embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    # 🧠 Build FAISS index
    vectorstore = FAISS.from_documents(chunks, embedding_model)

    # 💾 Save vectorstore locally
    vectorstore.save_local(save_path)
    print(f"📦 Vector store saved to: {save_path}")

    # 🔍 Save chunk contents (for debugging or transparency)
    if save_metadata:
        with open(os.path.join(save_path, "metadata.pkl"), "wb") as f:
            pickle.dump([chunk.page_content for chunk in chunks], f)
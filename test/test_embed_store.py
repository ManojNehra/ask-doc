# test/test_embed_store.py

import sys
import os

# Add project root to PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.embed_store import embed_and_store
from src.load_documents import load_and_split

def test_embed_and_store():
    file_path = "test/test_files/Manoj_Nehra_Resume.pdf"   # Ensure this exists
    persist_dir = "vectorstore/test_store"

    # Step 1: Load and split the document
    docs = load_and_split(file_path)
    assert len(docs) > 0, "No documents loaded from PDF."

    # Step 2: Embed and store vectors
    vector_store = embed_and_store(docs, persist_dir)

    # Step 3: Validate the returned object
    assert hasattr(vector_store, "persist"), "Vector store does not have 'persist' method"
    assert os.path.exists(persist_dir), "Persist directory was not created"

    print(f"Test passed. Stored vector DB at: {persist_dir}")
    print(f"Documents embedded: {len(docs)}")

if __name__ == "__main__":
    test_embed_and_store()
# askdoc_fastapi_backend/main.py
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import os
from pathlib import Path
from src.load_documents import load_and_split
from src.embed_store import embed_and_store
from src.ask import ask_question

app = FastAPI()

DATA_DIR = Path("docs")
VECTORSTORE_DIR = Path("vectorstore")
DATA_DIR.mkdir(parents=True, exist_ok=True)
VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/knowledge_bases")
def list_kbs():
    kbs = [f.name for f in DATA_DIR.iterdir() if f.is_dir()]
    return sorted(kbs)

@app.post("/api/knowledge_bases")
def create_kb(data: dict):
    kb_name = data.get("name")
    (DATA_DIR / kb_name).mkdir(parents=True, exist_ok=True)
    (VECTORSTORE_DIR / kb_name).mkdir(parents=True, exist_ok=True)
    return {"status": "created"}

@app.get("/api/knowledge_bases/{kb_name}/documents")
def list_docs(kb_name: str):
    path = DATA_DIR / kb_name
    if not path.exists():
        return JSONResponse(status_code=404, content={"error": "KB not found"})
    return os.listdir(path)

@app.post("/api/knowledge_bases/{kb_name}/documents")
def upload_docs(kb_name: str, files: List[UploadFile] = File(...)):
    kb_path = DATA_DIR / kb_name
    kb_path.mkdir(parents=True, exist_ok=True)
    all_documents = []
    for file in files:
        file_path = kb_path / file.filename
        with open(file_path, "wb") as f:
            f.write(file.file.read())
        chunks = load_and_split(file_path)
        for chunk in chunks:
            chunk.metadata["source"] = file.filename
        all_documents.extend(chunks)
    embed_and_store(all_documents, "vectorstore", kb_name)
    return {"status": "documents uploaded and embedded"}

@app.delete("/api/knowledge_bases/{kb_name}/documents/{doc_name}")
def delete_doc(kb_name: str, doc_name: str):
    path = DATA_DIR / kb_name / doc_name
    if path.exists():
        path.unlink()
        # Optional: refresh vectorstore again
        return {"status": "deleted"}
    return JSONResponse(status_code=404, content={"error": "File not found"})

@app.post("/api/ask")
def ask(data: dict):
    question = data.get("question")
    kb = data.get("kb")
    model = data.get("model")
    answer = ask_question(question, kb, model)
    return {"answer": answer}

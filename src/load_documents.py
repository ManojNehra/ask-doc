import os
import re
import fitz
import docx
from typing import List
from langchain_core.documents import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

def read_pdf(file_path: str) -> str:
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def read_docx(file_path: str) -> str:
    doc = docx.Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])

def read_text(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

def clean_text(text: str) -> str:
    # Remove excessive newlines and whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)          # Collapse multiple newlines
    text = re.sub(r"[ \t]{2,}", " ", text)          # Collapse multiple spaces/tabs
    text = re.sub(r"\u200b", "", text)              # Remove zero-width space
    text = text.strip()
    return text

def load_and_split(file_path: str, chunk_size: int = 800, chunk_overlap: int = 100) -> List[str]:
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        raw_text = read_pdf(file_path)
    elif ext == ".docx":
        raw_text = read_docx(file_path)
    elif ext == ".txt":
        raw_text = read_text(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")

    # Step 1: Clean raw text
    cleaned_text = clean_text(raw_text)
    # Step 2: Chunk
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""]
    )
    chunks = splitter.split_text(cleaned_text)
    # Optional: set metadata (e.g., source file name)
    documents = [Document(page_content=chunk, metadata={"source": os.path.basename(file_path)}) for chunk in chunks]
    return documents
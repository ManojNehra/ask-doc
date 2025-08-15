# 📚 Ask-Doc: A GenAI Q&A App over Your Own Documents

Ask-Doc is a lightweight, local-first GenAI-powered application that allows you to upload documents (PDF, DOCX, TXT), organize them into knowledge bases, and ask natural language questions to get precise answers backed by source references.

Built with Streamlit + LangChain + FAISS + HuggingFace + Ollama, it works offline with open models like `phi3:mini`, while also supporting Gemini 1.5 for more advanced inference.

---

## 🚀 Features

- ✅ Upload documents to **multiple Knowledge Bases (KBs)**
- ✅ Ask questions from a specific selected KB only
- ✅ Retrieve relevant chunks with exact **source snippets**
- ✅ Supports **phi3:mini** via Ollama (lightweight, local)
- ✅ Optional support for **Gemini 1.5 Pro** via LangChain
- ✅ Powered by FAISS vector store and HuggingFace embeddings

---

## 🧰 Tech Stack

| Component           | Tool / Library                          |
|---------------------|------------------------------------------|
| UI                  | Streamlit                               |
| Embeddings          | HuggingFace (MiniLM)                    |
| Vector Store        | FAISS (local)                           |
| LLM (local)         | Ollama (`phi3:mini`)                    |
| LLM (cloud, optional)| Google Gemini via `langchain-google-genai` |
| Chaining / RAG      | LangChain                               |
| Environment Mgmt    | Poetry                                  |

---

## 📂 Folder Structure
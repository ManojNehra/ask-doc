import os
import pickle
from pathlib import Path
from dotenv import load_dotenv
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.chat_models import ChatOllama
from langchain.prompts import PromptTemplate

load_dotenv()

VECTORSTORE_DIR = "vectorstore"

def get_llm(model_name: str = "ollama:phi3:mini"):
    if model_name.startswith("ollama:"):
        return ChatOllama(model=model_name.split(":")[1], temperature=0)
    elif model_name == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model="gemini-1.5-pro-latest", temperature=0)
    else:
        raise ValueError(f"Unsupported model: {model_name}")

def load_qa_pipeline(kb_name: str, model_name: str = "ollama:phi3:mini") -> RetrievalQA:
    index_dir = os.path.join(VECTORSTORE_DIR, kb_name)
    metadata_path = os.path.join(index_dir, "metadata.pkl")

    faiss_file = os.path.join(index_dir, "index.faiss")
    pkl_file = os.path.join(index_dir, "index.pkl")
    if not os.path.exists(faiss_file) or not os.path.exists(pkl_file):
        raise FileNotFoundError(f"FAISS index files not found in {index_dir}. Please run embedding step first.")

    embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = FAISS.load_local(index_dir, embeddings=embedding_model, allow_dangerous_deserialization=True)

    if os.path.exists(metadata_path):
        with open(metadata_path, "rb") as f:
            _ = pickle.load(f)

    llm = get_llm(model_name)

    QA_PROMPT = PromptTemplate(input_variables=["context", "question"],
                               template="""
                               You are a helpful assistant. Use ONLY the following context to answer the question.
                               If you don’t know the answer from the context, just say “I don’t know.” Don’t try to make up an answer.
                               Context:
                               {context}
                               Question: {question}
                               Answer:
                               """
    )


    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        chain_type_kwargs={"prompt": QA_PROMPT},
        retriever=vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 4}),
        return_source_documents=True
    )
    return qa_chain

def ask_question(question: str, kb_name: str, model_name: str = "ollama:phi3:mini") -> str:
    try:
        qa_pipeline = load_qa_pipeline(kb_name, model_name)
        result = qa_pipeline(question)
    except Exception as e:
        return f"❌ Error: {str(e)}"
    
    # Print matched docs
    for doc in result["source_documents"]:
        print("📄 Source file:", doc.metadata.get("source", "Unknown"))
        print("🔹 Content snippet:", doc.page_content[:200])

    answer = result["result"]
    sources = result["source_documents"]
    source_files = set()

    for doc in sources:
        file_name = Path(doc.metadata.get("source", "Unknown")).name
        source_files.add(file_name)

    source_text = "\n".join(f"- {s}" for s in source_files) or "No sources."

    final_answer = f"**Answer:**\n{answer}\n\n📚 **Sources:**\n{source_text}"
    return final_answer

if __name__ == "__main__":
    kb = input("Enter KB name (e.g., resume_index): ")
    while True:
        q = input("❓ Ask a question (or type 'exit'): ")
        if q.lower() in ("exit", "quit"): break
        print(ask_question(q, kb))
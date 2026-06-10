import torch

from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig, pipeline

from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings, HuggingFacePipeline

import os
import shutil
from dotenv import load_dotenv
from groq import Groq

# =========================
# Configuration
# =========================
PDF_FOLDER = "./documents"
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
CHROMA_INDEX_PATH = "chroma_path"

CHUNK_SIZE = 600
CHUNK_OVERLAP = 100
TOP_K = 4
MAX_NEW_TOKENS = 180

# =========================
# Build or load ChromaDB index
# =========================

def build_vectorstore(pdf_folder: str, chroma_path: str):
    # 1. If an old database exists at that path, wipe it clean!
    if os.path.exists(chroma_path):
        shutil.rmtree(chroma_path)

    loader = PyPDFDirectoryLoader(pdf_folder)
    documents = loader.load()

    if not documents:
        raise ValueError(f"No PDF documents found in folder: {pdf_folder}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    splits = splitter.split_documents(documents)

    embeddings = build_embeddings()

    # 2. This will now build a completely fresh index from scratch
    vectorstore = Chroma.from_documents(
        documents=splits,
        embedding=embeddings,
        persist_directory=chroma_path
    )

    # print(f"Loaded {len(documents)} PDF pages/documents.")
    # print(f"Created {len(splits)} chunks.") # This number should now drop significantly!
    # print(f"Saved ChromaDB database to: {chroma_path}")

    return vectorstore

def load_vectorstore(chroma_path: str):
    embeddings = build_embeddings()

    # Load the existing database from the directory
    vectorstore = Chroma(
        persist_directory=chroma_path,
        embedding_function=embeddings
    )

    # print(f"Loaded ChromaDB database from: {chroma_path}")
    return vectorstore

# =========================
# Build embeddings
# =========================
def build_embeddings():
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL_NAME
    )
    return embeddings
# =========================
# Prompt builder
# =========================
def format_docs(docs):
    parts = []
    for i, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page", "unknown")
        parts.append(
            f"[Document {i}] Source: {source}, Page: {page}\n{doc.page_content}"
        )
    return "\n\n".join(parts)

def build_prompt_native(question: str, docs):
    context = format_docs(docs)
    
    # Keep instructions completely separate from the data
    system_instruction = (
        "You are a helpful assistant for retrieval-augmented question answering.\n"
        "Use only the provided context to answer the question. Give one concise final answer.\n"
        "After your answer, write a line starting with: Sources:\n"
        "Do not repeat yourself.\n"
        "If the answer is not in the context, say exactly:\n"
        "I could not find that in the provided documents."
    )
    
    user_content = f"Context:\n{context}\n\nQuestion:\n{question}\n\nAnswer:"
    
    return system_instruction, user_content

# Ensure your environment variables (like GROQ_API_KEY) are loaded
load_dotenv()

class PDFRAGSystem:
    def __init__(self, pdf_folder: str, chroma_path: str):
        self.pdf_folder = pdf_folder
        self.chroma_path = chroma_path
        
        # 1. Replace the heavy local LLM build with the lightweight Groq client
        self.client = Groq() 
        self.vectorstore = None

    def build_index(self):
        # (This stays exactly the same)
        self.vectorstore = build_vectorstore(self.pdf_folder, self.chroma_path)

    def load_index(self):
        # (This stays exactly the same)
        self.vectorstore = load_vectorstore(self.chroma_path)

    def ask(self, question: str, top_k: int = 4):
        if self.vectorstore is None:
            raise ValueError("Vector store is not loaded. Call build_index() or load_index() first.")

        # Retrieval phase stays identical
        retriever = self.vectorstore.as_retriever(search_kwargs={"k": top_k})
        docs = retriever.invoke(question)

        print("\nRetrieved documents:\n")
        for i, doc in enumerate(docs, start=1):
            source = doc.metadata.get("source", "unknown")
            page = doc.metadata.get("page", "unknown")
            preview = doc.page_content[:50].replace("\n", " ")
            print(f"{i}. source={source}, page={page} - related text='{preview}...")

        system_prompt, user_prompt = build_prompt_native(question, docs)
        # # --- ADD THIS TEMPORARY DEBUG PRINT ---
        # print("\n=== DEBUG: EXACT PROMPT SENT TO GROQ ===")
        # print(f"system_prompt:\n{system_prompt}\n")
        # print(f"user_prompt:\n{user_prompt}\n")
        # print("=========================================\n")

        chat_completion = self.client.chat.completions.create(
            messages=[
                {
                    "role": "system", 
                    "content": system_prompt # The rules go here
                },
                {
                    "role": "user", 
                    "content": user_prompt # The raw data goes here
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.0 
        )

        # 4. Extract the generated string from the API response
        answer = chat_completion.choices[0].message.content

        print("\nAnswer:\n")
        print(answer)


# # =========================
# # Example usage - simple prompt
# # =========================
# rag = PDFRAGSystem(PDF_FOLDER, CHROMA_INDEX_PATH)

# # First time: build index from PDFs and save it
# rag.build_index()
# rag.load_index()
# rag.ask("Do you recommend Dr Thamar Solorio?")


# =========================
# Command Line Interface
# =========================
def run_cli():
    print("\n" + "="*60)
    print(" 🎓 Welcome to The Unofficial Guide (UH CS Edition) 🎓")
    print("="*60)
    print("Booting up the RAG system... connecting to ChromaDB...")
    
    # Initialize your system (make sure your folder paths match your setup)
    pdf_directory = "documents"
    chroma_directory = "chroma_db"
    
    rag_system = PDFRAGSystem(pdf_directory, chroma_directory)
    
    # Try to load existing index; if it fails, build a new one
    rag_system.build_index()
    rag_system.load_index()
        

    print("\nSystem ready! Ask me anything about UH CS professors.")
    print("Type 'exit' or 'quit' at any time to close the program.")
    print("-" * 60)

    # The interactive loop
    while True:
        user_query = input("\n🤔 Your Question: ").strip()
        
        # Exit condition
        if user_query.lower() in ['exit', 'quit']:
            print("\nShutting down The Unofficial Guide. Good luck with your classes!\n")
            break
            
        # Skip empty inputs
        if not user_query:
            continue
            
        print("\n🔍 Searching the student archives...")
        
        try:
            # Call your existing ask method
            rag_system.ask(user_query)
        except Exception as e:
            print(f"\n❌ An error occurred: {e}")
            
        print("-" * 60)

# Run the program
if __name__ == "__main__":
    run_cli()
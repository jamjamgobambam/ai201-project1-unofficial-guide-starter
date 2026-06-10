import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Paths
BASE_DIR = Path(__file__).parent
DOCUMENTS_DIR = BASE_DIR / "documents"
CHROMA_DIR = BASE_DIR / "chroma_db"

# Chunking — tuned for mixed student reviews and guide sections
CHUNK_SIZE = 400
CHUNK_OVERLAP = 80

# Retrieval
TOP_K = 5
RELEVANCE_THRESHOLD = 0.75  # filter chunks with distance above this

# Embedding
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# LLM
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = "llama-3.3-70b-versatile"

# ChromaDB collection name
COLLECTION_NAME = "unc_dining_guide"

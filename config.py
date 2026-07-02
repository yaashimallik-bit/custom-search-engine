import os
from dotenv import load_dotenv

# This loads the variables from your .env file
load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")

# Search Settings
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K = 5
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-4o-mini"

# Collection name (This was likely missing!)
COLLECTION_NAME = "documents"

print("✅ Config loaded successfully!")
VECTOR_SIZE = 1536


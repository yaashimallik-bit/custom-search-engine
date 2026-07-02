from openai import OpenAI
from config import OPENAI_API_KEY, EMBEDDING_MODEL

# Initialize the OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

def get_embedding(text):
    """Get embedding for a single text chunk"""
    try:
        # Clean the text to ensure no empty strings are sent
        text = text.replace("\n", " ")
        response = client.embeddings.create(
            input=[text],
            model=EMBEDDING_MODEL
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"❌ Error getting embedding: {e}")
        return None

def batch_embed(texts, batch_size=100):
    """Get embeddings for a list of text chunks"""
    embeddings = []
    try:
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i+batch_size]
            response = client.embeddings.create(
                input=batch,
                model=EMBEDDING_MODEL
            )
            embeddings.extend([r.embedding for r in response.data])
        return embeddings
    except Exception as e:
        print(f"❌ Error in batch embedding: {e}")
        return None

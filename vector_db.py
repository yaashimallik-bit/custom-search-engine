from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from config import QDRANT_URL, COLLECTION_NAME

class VectorDB:
    def __init__(self):
        # We initialize the client
        self.client = QdrantClient(url=QDRANT_URL)
        self.collection = COLLECTION_NAME
        
    def create_collection(self, vector_size=1536):
        try:
            self.client.recreate_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE)
            )
            print(f"✅ Collection '{self.collection}' created!")
            return True
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    def upsert(self, points):
        try:
            self.client.upsert(collection_name=self.collection, points=points)
            return True
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    def search(self, vector, limit=5):
        try:
            # We use 'query_points' which is the newest Qdrant method
            response = self.client.query_points(
                collection_name=self.collection,
                query=vector,
                limit=limit
            )
            # This returns the points directly
            return response.points
        except Exception as e:
            print(f"❌ Error searching: {e}")
            return []

    def get_stats(self):
        try:
            info = self.client.get_collection(self.collection)
            return {
                'name': self.collection,
                'points': info.points_count,
                'vector_size': info.config.params.vectors.size
            }
        except Exception as e:
            return None

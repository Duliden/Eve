import chromadb
from sentence_transformers import SentenceTransformer
from core.config import Config
import logging

logger = logging.getLogger(__name__)

class MemoryManager:
    def __init__(self):
        logger.info(f"Initializing MemoryManager with path: {Config.CHROMA_PERSIST_DIRECTORY}")
        self.client = chromadb.PersistentClient(path=Config.CHROMA_PERSIST_DIRECTORY)
        self.encoder = SentenceTransformer(Config.EMBEDDING_MODEL_NAME)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(name="conversation_history")

    def add_memory(self, text: str, metadata: dict = None):
        """Adds a text memory to the database."""
        try:
            import uuid
            mem_id = str(uuid.uuid4())
            embedding = self.encoder.encode([text]).tolist()
            
            self.collection.add(
                documents=[text],
                embeddings=embedding,
                metadatas=[metadata or {}],
                ids=[mem_id]
            )
            logger.info(f"Added memory: {mem_id}")
        except Exception as e:
            logger.error(f"Error adding memory: {e}")

    def query_memory(self, query_text: str, n_results: int = 3) -> list:
        """Retrieves relevant memories filtered by similarity threshold."""
        try:
            query_embedding = self.encoder.encode([query_text]).tolist()
            
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=n_results,
                include=['documents', 'distances']
            )
            
            # Chroma returns list of lists for documents and distances
            if not results['documents']:
                return []

            documents = results['documents'][0]
            distances = results['distances'][0]
            
            # Filter by threshold (L2 distance: 0 is identical, higher is further)
            filtered_docs = []
            for doc, dist in zip(documents, distances):
                if dist <= Config.MEMORY_THRESHOLD:
                    filtered_docs.append(doc)
                else:
                    logger.debug(f"Filtered out memory '{doc[:30]}...' with distance {dist}")

            return filtered_docs
        except Exception as e:
            logger.error(f"Error querying memory: {e}")
            return []

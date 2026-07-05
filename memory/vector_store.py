import chromadb
from chromadb.utils.embedding_functions.ollama_embedding_function import OllamaEmbeddingFunction
from loguru import logger
from config.settings import STORAGE_DIR
from cryptography.fernet import Fernet
import os

VECTOR_DB_PATH = STORAGE_DIR / "chroma_db"
KEY_PATH = STORAGE_DIR / ".memory_key"

class VectorStore:
    """
    Handles ChromaDB collections and Ollama embeddings for Project, Knowledge, and Personal Memory.
    """
    def __init__(self):
        VECTOR_DB_PATH.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(VECTOR_DB_PATH))
        
        # Initialize Ollama nomic-embed-text embedding function
        self.embedding_fn = OllamaEmbeddingFunction(
            model_name="nomic-embed-text",
            url="http://localhost:11434/api/embeddings"
        )
        
        # Ensure collections exist
        self.collections = {
            "project_memory": self.client.get_or_create_collection(name="project_memory", embedding_function=self.embedding_fn),
            "knowledge_memory": self.client.get_or_create_collection(name="knowledge_memory", embedding_function=self.embedding_fn),
            "personal_memory": self.client.get_or_create_collection(name="personal_memory", embedding_function=self.embedding_fn),
            "archive_memory": self.client.get_or_create_collection(name="archive_memory", embedding_function=self.embedding_fn)
        }
        
        self._init_encryption()

    def _init_encryption(self):
        """Initializes the encryption key for Personal Memory."""
        if not KEY_PATH.exists():
            key = Fernet.generate_key()
            with open(KEY_PATH, "wb") as f:
                f.write(key)
        
        with open(KEY_PATH, "rb") as f:
            self.cipher = Fernet(f.read())

    def _encrypt(self, text: str) -> str:
        return self.cipher.encrypt(text.encode()).decode()

    def _decrypt(self, text: str) -> str:
        return self.cipher.decrypt(text.encode()).decode()

    def save(self, pillar: str, memory_id: str, document: str, metadata: dict):
        if pillar not in self.collections:
            raise ValueError(f"Invalid memory pillar: {pillar}")
            
        if pillar == "personal_memory":
            document = self._encrypt(document)
            
        collection = self.collections[pillar]
        collection.upsert(
            documents=[document],
            metadatas=[metadata],
            ids=[memory_id]
        )
        logger.debug(f"Saved memory to {pillar} [ID: {memory_id}]")

    def search(self, pillar: str, query: str, n_results: int = 5) -> list:
        if pillar not in self.collections:
            raise ValueError(f"Invalid memory pillar: {pillar}")
            
        collection = self.collections[pillar]
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        memories = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                if pillar == "personal_memory":
                    doc = self._decrypt(doc)
                memories.append({
                    "id": results['ids'][0][i],
                    "document": doc,
                    "metadata": results['metadatas'][0][i]
                })
        return memories

vector_store = VectorStore()

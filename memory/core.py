import datetime
import uuid
from loguru import logger
from memory.vector_store import vector_store
from memory.relational_store import relational_store

class MemoryManager:
    """
    Enterprise Unified Memory Engine.
    Routes data to either the Vector Store (ChromaDB) or Relational Store (SQLite).
    """
    
    VECTOR_PILLARS = ["project_memory", "knowledge_memory", "personal_memory", "archive_memory"]
    RELATIONAL_PILLARS = ["chat_memory", "task_memory"]

    def save(self, pillar: str, content: str, metadata: dict = None, session_id: str = None):
        """Intelligently routes save requests to the correct store."""
        logger.info(f"[MemoryManager] Saving to pillar: {pillar}")
        
        if metadata is None:
            metadata = {}
            
        timestamp = datetime.datetime.now().isoformat()
        metadata['timestamp'] = timestamp
        
        if pillar in self.VECTOR_PILLARS:
            memory_id = str(uuid.uuid4())
            # Default metadata fields
            metadata.setdefault("importance", 5)
            metadata.setdefault("source", "user")
            
            vector_store.save(pillar, memory_id, content, metadata)
            
        elif pillar == "chat_memory":
            if not session_id:
                raise ValueError("session_id is required for chat_memory.")
            role = metadata.get("role", "user")
            relational_store.save_message(session_id, role, content, timestamp)
            
        else:
            logger.error(f"Unknown memory pillar or unimplemented: {pillar}")

    def retrieve(self, pillar: str, query: str = None, session_id: str = None, limit: int = 5) -> list:
        """Retrieves data based on the pillar."""
        logger.info(f"[MemoryManager] Retrieving from pillar: {pillar}")
        
        if pillar in self.VECTOR_PILLARS:
            if not query:
                raise ValueError("query is required for vector retrieval.")
            results = vector_store.search(pillar, query, n_results=limit)
            
            # Simple Scoring (In production, weigh Recency and Importance)
            # Higher importance items float to the top
            results.sort(key=lambda x: x['metadata'].get('importance', 0), reverse=True)
            return results
            
        elif pillar == "chat_memory":
            if not session_id:
                raise ValueError("session_id is required for chat retrieval.")
            return relational_store.get_messages(session_id, limit=limit)
            
        return []

    def summarize(self, session_id: str):
        """
        Triggered when chat history gets too long.
        Would call LLM, compress chat into knowledge, and push raw logs to archive.
        """
        logger.warning(f"[MemoryManager] Summarize not fully implemented yet for {session_id}")
        pass

memory_manager = MemoryManager()

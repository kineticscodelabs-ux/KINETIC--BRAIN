from typing import Dict, Any, List
from loguru import logger
from memory.core import memory_manager

class ContextBuilder:
    """
    Smartly builds the context window to save tokens.
    Instead of passing the entire history, it pulls only relevant steps and active memory.
    """
    
    _memory_cache = {}

    @classmethod
    def build_context(cls, workflow_id: str, current_step: int, plan: List[dict], user_intent: str) -> Dict[str, Any]:
        logger.info(f"Building optimized context for step {current_step} of workflow {workflow_id}")
        
        # Cache memory per workflow to prevent hammering ChromaDB
        if workflow_id not in cls._memory_cache:
            cls._memory_cache[workflow_id] = memory_manager.retrieve(
                pillar="knowledge_memory", 
                query=user_intent,
                limit=2
            )
        
        relevant_memories = cls._memory_cache[workflow_id]
        
        # Get just the current step and the immediate previous step context
        previous_step = plan[current_step - 1] if current_step > 0 else None
        active_step = plan[current_step] if current_step < len(plan) else None
        
        context = {
            "workflow_id": workflow_id,
            "user_intent": user_intent,
            "current_step_details": active_step,
            "previous_step_result": previous_step.get("result", "N/A") if previous_step else "None",
            "relevant_memory": [m['document'] for m in relevant_memories],
            "allowed_tools": ["filesystem_write", "terminal", "filesystem_read"] # Dynamic in production
        }
        
        return context

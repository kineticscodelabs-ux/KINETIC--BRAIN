import json
from loguru import logger
from config.prompt_loader import PromptLoader
from llm.ollama_manager import llm_manager

class MasterRouter:
    """
    The Master Router receives the raw user input, loads the router prompt,
    and queries the LLM to classify and route the task to the correct capability.
    """
    def __init__(self):
        self.agent_name = "router"
        # The router uses the reasoning model (Qwen) because it requires logic
        self.capability_needed = "reasoning"

    def route_task(self, user_input: str) -> dict:
        """
        Takes the user input, formats the router prompt, and returns a JSON dict of the route.
        """
        logger.info(f"MasterRouter received input: '{user_input}'")
        
        # 1. Load the dynamic prompt for the router
        system_prompt = PromptLoader.load(self.agent_name, version="v1")
        
        # 2. Query the LLM (Capability-Based Routing)
        # We explicitly ask the LLM to output ONLY JSON.
        response_text = llm_manager.generate(
            capability=self.capability_needed,
            prompt=f"User Input:\n{user_input}\n\nOutput ONLY valid JSON.",
            system=system_prompt
        )

        # 3. Parse the JSON response
        try:
            # Clean up the response in case the model wrapped it in markdown code blocks
            clean_json = response_text.strip()
            if clean_json.startswith("```json"):
                clean_json = clean_json.replace("```json", "", 1)
            if clean_json.endswith("```"):
                clean_json = clean_json[:clean_json.rfind("```")]
                
            route_data = json.loads(clean_json.strip())
            
            # Observability log for successful routing
            PromptLoader.log_observability(
                agent=self.agent_name,
                model=llm_manager.current_model or "qwen2.5:3b",
                duration_sec=0.0, # Timing logic to be added
                tokens=0,
                tools_used=[],
                success=True
            )
            
            logger.success(f"Successfully routed task. Target: {route_data.get('target_capability')}")
            return route_data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Router JSON. Raw output: {response_text}")
            PromptLoader.log_observability(
                agent=self.agent_name,
                model=llm_manager.current_model or "qwen2.5:3b",
                duration_sec=0.0,
                tokens=0,
                tools_used=[],
                success=False,
                error=str(e)
            )
            # Fallback policy
            return {
                "task_type": "chat",
                "target_capability": "reasoning",
                "extracted_intent": "Failed to parse intent.",
                "requires_memory": False,
                "urgency": 1
            }

master_router = MasterRouter()

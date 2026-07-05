import requests
import json
from loguru import logger
from config.models import ModelRegistry
from config.settings import OLLAMA_BASE_URL

class ModelManager:
    def __init__(self):
        self.base_url = OLLAMA_BASE_URL
        self.current_model = None

    def _unload_model(self, model_name: str):
        """Forces Ollama to unload the model from RAM to save memory."""
        logger.debug(f"Unloading model: {model_name} from RAM...")
        try:
            url = f"{self.base_url}/api/generate"
            payload = {
                "model": model_name,
                "keep_alive": 0
            }
            requests.post(url, json=payload, timeout=5)
            logger.info(f"Model {model_name} unloaded successfully.")
        except Exception as e:
            logger.error(f"Failed to unload model {model_name}: {e}")

    def generate(self, capability: str, prompt: str, system: str = "") -> str:
        """
        Generates a response using Capability-Based Routing.
        Example: generate(capability="coding", prompt="Write python script")
        """
        try:
            model_config = ModelRegistry.find_by_capability(capability)
        except ValueError as e:
            logger.error(e)
            return f"Error: {e}"

        model_name = model_config.name
        
        logger.info(f"Routing to {model_name} based on capability: '{capability}'")
        
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": model_name,
            "prompt": prompt,
            "system": system,
            "stream": False,
            "options": {
                "num_ctx": model_config.num_ctx,
                "num_predict": model_config.num_predict,
                "temperature": model_config.temperature,
                "top_p": model_config.top_p,
                "top_k": model_config.top_k,
                "repeat_penalty": model_config.repeat_penalty,
                "stop": model_config.stop_tokens,
                "num_gpu": model_config.num_gpu
            },
            "keep_alive": model_config.keep_alive # Critical for RAM optimization
        }
        
        for attempt in range(model_config.retries):
            try:
                response = requests.post(url, json=payload, timeout=model_config.timeout)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "")
            except requests.exceptions.RequestException as e:
                logger.error(f"Attempt {attempt + 1}/{model_config.retries} failed for {model_name}: {e}")
                if attempt == model_config.retries - 1:
                    return f"Error: {e}"

llm_manager = ModelManager()

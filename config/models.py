from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from loguru import logger

class ModelConfig(BaseModel):
    name: str  # e.g., "qwen2.5:3b"
    description: str
    
    # Context & Generation Params
    num_ctx: int = 8192
    num_predict: int = 4096
    temperature: float = 0.2
    top_p: float = 0.9
    top_k: int = 40
    repeat_penalty: float = 1.1
    stop_tokens: List[str] = Field(default_factory=list)
    
    # Execution & System Params
    keep_alive: int = 0
    timeout: int = 120
    retries: int = 3
    
    # Hardware & Memory Params
    ram_required_mb: int = 2500
    num_gpu: int = 1
    priority: int = 1  # Lower number = higher priority to keep in memory
    preload: bool = False
    
    # CAPABILITY BASED ROUTING (The core brain)
    supports: List[str] = Field(default_factory=list)

class ModelRegistry:
    _models: Dict[str, ModelConfig] = {}

    @classmethod
    def register(cls, model_config: ModelConfig):
        cls._models[model_config.name] = model_config
        logger.debug(f"Registered model: {model_config.name} with capabilities {model_config.supports}")

    @classmethod
    def unregister(cls, model_name: str):
        if model_name in cls._models:
            del cls._models[model_name]
            logger.debug(f"Unregistered model: {model_name}")

    @classmethod
    def list_models(cls) -> List[str]:
        return list(cls._models.keys())

    @classmethod
    def find_by_capability(cls, capability: str) -> ModelConfig:
        """Returns the first model that supports the requested capability."""
        for model in cls._models.values():
            if capability in model.supports:
                return model
        raise ValueError(f"No model found supporting capability: {capability}")

# Register Base Models
ModelRegistry.register(
    ModelConfig(
        name="qwen2.5:3b",
        description="Core Reasoning and Planning Model",
        num_ctx=8192,
        temperature=0.2,
        keep_alive=0,
        ram_required_mb=2500,
        priority=1,
        supports=["reasoning", "planning", "review", "json"]
    )
)

ModelRegistry.register(
    ModelConfig(
        name="phi4-mini",
        description="Dedicated Coding and Execution Engine",
        num_ctx=4096,
        temperature=0.1,  # Lower temp for precise coding
        keep_alive=0,
        ram_required_mb=2500,
        priority=2,
        supports=["coding", "tool_call", "scripting"]
    )
)

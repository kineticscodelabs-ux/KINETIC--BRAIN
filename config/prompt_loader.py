import os
import time
from pathlib import Path
import datetime
import platform
import psutil
from loguru import logger
from typing import Dict, Any, List

# Setup core paths
BASE_DIR = Path(__file__).resolve().parent.parent
PROMPTS_DIR = BASE_DIR / "prompts"
LOG_DIR = BASE_DIR / "logs"

# Ensure log directory exists
os.makedirs(LOG_DIR, exist_ok=True)
# Set up observability logger
logger.add(LOG_DIR / "observability.log", rotation="10 MB", level="INFO")

class PromptLoader:
    """
    Dynamically loads, caches, and renders Markdown-based prompts.
    """
    _cache: Dict[str, str] = {}

    @classmethod
    def get_dynamic_context(cls, custom_context: dict = None) -> dict:
        """Collects dynamic system info to inject into prompts."""
        try:
            ram_info = f"{psutil.virtual_memory().total / (1024 ** 3):.2f} GB"
        except Exception:
            ram_info = "Unknown"

        # Base dynamic context
        context = {
            "current_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "os_info": platform.system() + " " + platform.release(),
            "ram_info": ram_info,
            "cwd": os.getcwd(),
            "installed_models": "qwen2.5:3b, phi4-mini", # Future: Fetch from Ollama list
            "capabilities": "planning, coding, research, filesystem, terminal, office, vision, git", # Future: Fetch from CapabilityRegistry
            "tools": cls._get_tool_schemas(),
            "mcp_servers": "None at the moment.", # Future: Connect to MCP clients
            "workflow_step": "",
            "history_summary": "",
            "reflection": ""
        }

        # Override with custom context (e.g. current workflow, history, reflection)
        if custom_context:
            context.update(custom_context)

        return context

    @classmethod
    def load(cls, agent_name: str, version: str = "v1", custom_context: dict = None) -> str:
        """
        Loads the markdown prompt from cache or disk.
        Example: PromptLoader.load("planner", version="v1")
        """
        cache_key = f"{version}/{agent_name}"
        
        if cache_key not in cls._cache:
            prompt_path = PROMPTS_DIR / version / f"{agent_name}.md"
            if not prompt_path.exists():
                raise FileNotFoundError(f"Prompt file not found: {prompt_path}")
                
            with open(prompt_path, "r", encoding="utf-8") as f:
                cls._cache[cache_key] = f.read()
                
        template = cls._cache[cache_key]
        
        # Inject dynamic context variables
        context = cls.get_dynamic_context(custom_context)
        
        try:
            rendered_prompt = template
            for key, value in context.items():
                rendered_prompt = rendered_prompt.replace('{' + key + '}', str(value))
            return rendered_prompt
        except Exception as e:
            logger.error(f"Failed to format prompt {cache_key}: {e}")
            raise

    @classmethod
    def log_observability(cls, agent: str, model: str, duration_sec: float, tokens: int, tools_used: List[str], success: bool, error: str = ""):
        """
        Observability logger to track agent metrics.
        """
        log_entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "agent": agent,
            "model": model,
            "duration_sec": round(duration_sec, 2),
            "tokens_generated": tokens,
            "tools_used": tools_used,
            "success": success,
            "error_msg": error
        }
        logger.info(f"OBSERVABILITY METRIC: {log_entry}")

    @classmethod
    def _get_tool_schemas(cls) -> str:
        """Fetches all registered tools and formats their schemas for the LLM."""
        try:
            from tools.registry import tool_registry
            import json
            
            schemas = []
            for name, meta in tool_registry._metadata.items():
                schema = {
                    "tool": name,
                    "description": meta.description,
                    "args": meta.input_schema
                }
                schemas.append(json.dumps(schema))
            return "\n".join(schemas)
        except ImportError:
            return "Tools registry not yet initialized."

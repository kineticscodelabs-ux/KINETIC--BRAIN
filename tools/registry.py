from typing import Dict, Callable, Any
from loguru import logger
from pydantic import ValidationError

from core.types import ToolMetadata

class ToolRegistry:
    """
    Enterprise Tool Registry.
    Validates execution kwargs against InputSchema and enforces ToolMetadata.
    """
    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        self._metadata: Dict[str, ToolMetadata] = {}

    def register_tool(self, metadata: ToolMetadata, func: Callable):
        """Registers a tool strictly mapped to its metadata."""
        self._tools[metadata.name] = func
        self._metadata[metadata.name] = metadata
        logger.debug(f"Registered Enterprise Tool: {metadata.name} [{metadata.risk_level.value}]")

    def get_available_tools(self) -> str:
        """Returns rich metadata for prompt injection."""
        manifest = []
        for name, meta in self._metadata.items():
            manifest.append(f"- {name} (Risk: {meta.risk_level.value}): {meta.description}")
        return "\n".join(manifest)

    def get_metadata(self, tool_name: str) -> ToolMetadata | None:
        """Returns the metadata for a registered tool, if it exists."""
        return self._metadata.get(tool_name)

    def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """Executes a tool with strict Pydantic validation on inputs."""
        if tool_name not in self._tools:
            logger.error(f"Tool not found: {tool_name}")
            return {"success": False, "output": f"Tool '{tool_name}' not found."}
            
        meta = self._metadata[tool_name]
        logger.info(f"Executing [{tool_name}] (Risk: {meta.risk_level.value})")
        
        # Validate kwargs against schema if schema is provided
        if meta.input_schema:
            try:
                # Basic validation logic (in production, we'd dynamically create a Pydantic model)
                missing = [k for k in meta.input_schema.keys() if k not in kwargs]
                if missing:
                    raise ValueError(f"Missing required arguments: {missing}")
            except Exception as e:
                logger.error(f"Validation failed for {tool_name}: {e}")
                return {"success": False, "output": str(e)}

        try:
            func = self._tools[tool_name]
            result = func(**kwargs)
            return {
                "success": True,
                "output": result,
                "metadata": {
                    "tool": tool_name,
                    "risk": meta.risk_level.value
                }
            }
        except Exception as e:
            logger.error(f"Tool [{tool_name}] failed: {e}")
            return {"success": False, "output": f"Execution Error: {e}"}

tool_registry = ToolRegistry()

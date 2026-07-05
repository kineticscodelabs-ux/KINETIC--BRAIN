from core.execution_manager import execution_manager
from tools.registry import tool_registry
from core.types import ToolMetadata, CapabilityEnum, RiskLevel
from typing import Dict, Any

def execute_os_command(command: str, language: str = "bash") -> Dict[str, Any]:
    """Runs a command via the Execution Manager."""
    return execution_manager.execute_terminal(command, language=language)

# Register the tool
tool_registry.register_tool(
    ToolMetadata(
        name="terminal",
        description="Executes OS-level shell commands. Strictly bound by the Security Guardian.",
        capability=CapabilityEnum.TERMINAL,
        risk_level=RiskLevel.CRITICAL,
        input_schema={"command": "string", "language": "string"}
    ),
    execute_os_command
)

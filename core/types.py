from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class CapabilityEnum(str, Enum):
    REASONING = "reasoning"
    PLANNING = "planning"
    CODING = "coding"
    REVIEW = "review"
    FILESYSTEM = "filesystem"
    TERMINAL = "terminal"
    BROWSER = "browser"
    OFFICE = "office"
    VISION = "vision"
    MEMORY = "memory"

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class ToolMetadata(BaseModel):
    name: str
    description: str
    capability: CapabilityEnum
    risk_level: RiskLevel
    permission_required: bool = True
    timeout_seconds: int = 60
    input_schema: Dict[str, Any] = Field(default_factory=dict)
    output_schema: Dict[str, Any] = Field(default_factory=dict)

class AgentRequest(BaseModel):
    task_id: str
    session_id: str
    workflow_id: Optional[str] = None
    payload: str
    context: Dict[str, Any] = Field(default_factory=dict)
    memory_refs: List[str] = Field(default_factory=list)
    allowed_tools: List[str] = Field(default_factory=list)
    user_permissions: Dict[str, Any] = Field(default_factory=dict)

class AgentResponse(BaseModel):
    success: bool
    data: Dict[str, Any]
    latency: float = 0.0
    retries: int = 0
    raw_response: Optional[str] = None

class CoderOutput(BaseModel):
    tool: str
    args: Dict[str, Any] = Field(default_factory=dict)

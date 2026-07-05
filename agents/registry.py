from typing import Dict, Optional, Type
from loguru import logger
from core.types import CapabilityEnum
from agents.base_agent import BaseAgent
from agents.planner import planner_agent
from agents.coder import coder_agent
from agents.critic import critic_agent
from agents.memory_agent import memory_agent

class AgentRegistry:
    """
    Dynamically maps capabilities to the corresponding Agent instances.
    """
    def __init__(self):
        self._agents: Dict[CapabilityEnum, BaseAgent] = {
            CapabilityEnum.PLANNING: planner_agent,
            CapabilityEnum.CODING: coder_agent,
            CapabilityEnum.REVIEW: critic_agent,
            CapabilityEnum.MEMORY: memory_agent
        }

    def register(self, capability: CapabilityEnum, agent: BaseAgent):
        self._agents[capability] = agent
        logger.debug(f"Registered Agent for Capability: {capability.value}")

    def get_agent(self, capability: CapabilityEnum) -> Optional[BaseAgent]:
        agent = self._agents.get(capability)
        if not agent:
            logger.error(f"No agent found for capability: {capability.value}")
        return agent

agent_registry = AgentRegistry()

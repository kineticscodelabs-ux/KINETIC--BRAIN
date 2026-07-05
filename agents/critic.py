from agents.base_agent import BaseAgent
from core.types import AgentRequest, AgentResponse

class CriticAgent(BaseAgent):
    def __init__(self):
        super().__init__(agent_name="critic", capability_needed="review")

    def review_pipeline(self, request: AgentRequest) -> AgentResponse:
        """
        Executes the full 5-step review pipeline:
        Syntax -> Logic -> Security -> Performance -> Style
        """
        request.payload = f"[PIPELINE: SYNTAX -> LOGIC -> SECURITY -> PERFORMANCE -> STYLE]\n{request.payload}"
        return self.run(request)

critic_agent = CriticAgent()

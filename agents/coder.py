from agents.base_agent import BaseAgent
from core.types import AgentRequest, AgentResponse

class CoderAgent(BaseAgent):
    def __init__(self):
        super().__init__(agent_name="coder", capability_needed="coding")

    def generate(self, request: AgentRequest) -> AgentResponse:
        request.payload = f"[PIPELINE: GENERATE]\n{request.payload}"
        return self.run(request)
        
    def refactor(self, request: AgentRequest) -> AgentResponse:
        request.payload = f"[PIPELINE: REFACTOR]\n{request.payload}"
        return self.run(request)
        
    def explain(self, request: AgentRequest) -> AgentResponse:
        request.payload = f"[PIPELINE: EXPLAIN]\n{request.payload}"
        return self.run(request)
        
    def patch(self, request: AgentRequest) -> AgentResponse:
        request.payload = f"[PIPELINE: PATCH]\n{request.payload}"
        return self.run(request)

coder_agent = CoderAgent()

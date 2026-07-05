from agents.base_agent import BaseAgent
from core.types import AgentRequest, AgentResponse

class MemoryAgent(BaseAgent):
    def __init__(self):
        super().__init__(agent_name="memory", capability_needed="memory")

    def retrieve(self, request: AgentRequest) -> AgentResponse:
        request.payload = f"[ACTION: RETRIEVE]\n{request.payload}"
        return self.run(request)
        
    def save(self, request: AgentRequest) -> AgentResponse:
        request.payload = f"[ACTION: SAVE]\n{request.payload}"
        return self.run(request)
        
    def summarize(self, request: AgentRequest) -> AgentResponse:
        request.payload = f"[ACTION: SUMMARIZE]\n{request.payload}"
        return self.run(request)
        
    def archive(self, request: AgentRequest) -> AgentResponse:
        request.payload = f"[ACTION: ARCHIVE]\n{request.payload}"
        return self.run(request)

memory_agent = MemoryAgent()

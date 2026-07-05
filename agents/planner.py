from agents.base_agent import BaseAgent
from core.types import AgentRequest, AgentResponse

class PlannerAgent(BaseAgent):
    def __init__(self):
        super().__init__(agent_name="planner", capability_needed="planning")

    def plan_task(self, request: AgentRequest) -> AgentResponse:
        """
        Generates a granular JSON plan with dependencies (e.g., Step 3 depends on Step 2).
        """
        request.payload = f"Objective:\n{request.payload}\n\nEnsure you include 'depends_on' in each step."
        return self.run(request)

planner_agent = PlannerAgent()

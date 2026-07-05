import uuid
from loguru import logger
from core.state import WorkflowState, event_emitter, EventType
from core.context_builder import ContextBuilder
from core.types import AgentRequest, CapabilityEnum
from agents.registry import agent_registry
from tools.registry import tool_registry

class WorkflowEngine:
    """
    Manages state transitions, coordinates agents, and executes the E2E workflow.
    Interface is async-ready, but implementation is sync for now.
    """
    def __init__(self):
        self.active_workflows = {}
        self.ledger = {} # Maps workflow_id to a list of successful (tool_name, tool_args)

    def execute(self, user_intent: str) -> dict:
        """Main execution loop for a workflow."""
        workflow_id = str(uuid.uuid4())
        self.ledger[workflow_id] = []
        self._change_state(workflow_id, WorkflowState.CREATED)
        
        logger.info(f"Starting Workflow {workflow_id}: {user_intent}")
        
        try:
            # 1. Planning Phase
            self._change_state(workflow_id, WorkflowState.PLANNED)
            planner = agent_registry.get_agent(CapabilityEnum.PLANNING)
            
            # Setup Request for Planner
            planner_request = AgentRequest(
                task_id=workflow_id,
                session_id="local_cli",
                payload=user_intent
            )
            
            logger.info("Waiting for Planner to generate strategy...")
            planner_response = planner.run(planner_request)
            
            if not planner_response.success:
                raise ValueError(f"Planner failed: {planner_response.raw_response}")
                
            plan_data = planner_response.data
            plan_steps = plan_data.get("steps", [])
            
            if not plan_steps:
                logger.warning("Planner generated an empty plan.")
                return {"status": "success", "report": "No steps required."}
            
            # 2. Execution Phase
            self._change_state(workflow_id, WorkflowState.RUNNING)
            for i, step in enumerate(plan_steps):
                event_emitter.emit(EventType.TASK_STARTED, step=step)
                logger.info(f"Executing Step {i+1}: {step.get('action')}")
                
                context = ContextBuilder.build_context(workflow_id, i, plan_steps, user_intent)
                
                coder = agent_registry.get_agent(CapabilityEnum.CODING)
                coder_request = AgentRequest(
                    task_id=workflow_id,
                    session_id="local_cli",
                    payload=f"Action: {step.get('action')}\nExpected Outcome: {step.get('expected_outcome')}"
                )
                
                logger.info(f"Waiting for Coder to generate code for Step {i+1}...")
                coder_response = coder.run(coder_request)
                
                if not coder_response.success:
                    step["result"] = "Failed at Coder"
                    event_emitter.emit(EventType.TASK_FAILED, error=coder_response.raw_response)
                    raise RuntimeError(f"Coder failed: {coder_response.raw_response}")
                    
                code_data = coder_response.data
                tool_name = code_data.get("tool", "terminal")
                tool_args = code_data.get("args", {})
                
                logger.info(f"Executing tool '{tool_name}' with args {tool_args}...")
                
                # Guardian Interception
                meta = tool_registry.get_metadata(tool_name)
                if meta and meta.risk_level.value in ["CRITICAL"]:
                    # Since we are running via API, we cannot use input()
                    # For now, we instantly block CRITICAL tools in API mode.
                    # MEDIUM tools will be logged but allowed.
                    logger.warning(f"[GUARDIAN] Intercepted CRITICAL action: {tool_name}")
                    raise PermissionError(f"Guardian blocked CRITICAL execution of {tool_name} via API.")
                elif meta and meta.risk_level.value == "MEDIUM":
                    logger.info(f"[GUARDIAN] Allowing MEDIUM risk tool in API mode: {tool_name}")
                
                exec_result = tool_registry.execute_tool(tool_name, **tool_args)
                
                step["result"] = "Success" if exec_result.get("success") else "Execution Failed"
                step["execution_output"] = exec_result.get("output", "")
                
                if not exec_result.get("success"):
                    logger.error(f"Execution Error: {exec_result.get('output')}")
                    raise RuntimeError(f"Tool execution failed: {exec_result.get('output')}")
                else:
                    # Record for potential rollback
                    self.ledger[workflow_id].append((tool_name, tool_args))
                    
                event_emitter.emit(EventType.TASK_COMPLETED, step=step)
            
            self._change_state(workflow_id, WorkflowState.COMPLETED)
            return {"status": "success", "workflow_id": workflow_id, "report": plan_steps}
            
        except Exception as e:
            logger.error(f"Workflow Failed: {e}")
            self.rollback(workflow_id)
            self._change_state(workflow_id, WorkflowState.FAILED)
            event_emitter.emit(EventType.TASK_FAILED, error=str(e))
            return {"status": "failed", "error": str(e)}

    def rollback(self, workflow_id: str):
        """Reverses state changes made during the workflow."""
        logger.warning(f"Rolling back workflow {workflow_id}...")
        if workflow_id not in self.ledger or not self.ledger[workflow_id]:
            logger.info("Nothing to rollback.")
            return
            
        for tool_name, args in reversed(self.ledger[workflow_id]):
            reverse_tool, reverse_args = self._get_reverse_action(tool_name, args)
            if reverse_tool:
                logger.warning(f"Reversing [{tool_name}] -> Executing [{reverse_tool}]")
                # Bypass Guardian during automated rollback to avoid getting stuck
                tool_registry.execute_tool(reverse_tool, **reverse_args)
            else:
                logger.info(f"No reverse action defined for {tool_name}, skipping.")

    def _get_reverse_action(self, tool_name: str, args: dict) -> tuple:
        """Maps a tool to its inverse operation for state-revert."""
        if tool_name == "filesystem_create_folder":
            return ("filesystem_delete_folder", {"filepath": args.get("filepath")})
        elif tool_name == "filesystem_write":
            return ("filesystem_delete_file", {"filepath": args.get("filepath")})
        elif tool_name == "git_init":
            return ("filesystem_delete_folder", {"filepath": str(args.get("directory", "")) + "/.git"})
        return None, None

    def _change_state(self, workflow_id: str, new_state: WorkflowState):
        self.active_workflows[workflow_id] = new_state
        event_emitter.emit(EventType.STATE_CHANGED, workflow_id=workflow_id, state=new_state.value)

workflow_engine = WorkflowEngine()

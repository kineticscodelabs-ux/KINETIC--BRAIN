import subprocess
import os
from typing import Dict, Any
from loguru import logger
from security.permission_guardian import permission_guardian

class ExecutionManager:
    """
    Executes commands on the host OS.
    Always routes through the Security Guardian first.
    """
    def __init__(self):
        self.current_user = os.getlogin()

    def execute_terminal(self, command: str, context: dict = None, language: str = "bash") -> Dict[str, Any]:
        """
        Executes a terminal/shell command after Security Guardian approval.
        Supports routing to powershell or cmd based on language.
        """
        logger.info(f"ExecutionManager received command: {command}")
        
        # 1. Firewall Check
        is_approved, final_command = permission_guardian.analyze_request(
            user=self.current_user,
            execution_payload=command,
            context=context
        )
        
        if not is_approved:
            logger.warning(f"Execution Blocked: {command}")
            return {
                "status": "blocked",
                "output": "Command execution denied by Security Guardian.",
                "error": True
            }

        # 2. Execute
        logger.info(f"Executing approved command: {final_command}")
        try:
            # Route to powershell explicitly if the language demands it
            if language.lower() == "powershell":
                exec_cmd = ["powershell", "-Command", final_command]
                use_shell = False
            else:
                exec_cmd = final_command
                use_shell = True

            result = subprocess.run(
                exec_cmd,
                shell=use_shell,
                capture_output=True,
                text=True,
                timeout=120 # 2 minutes timeout for scripts
            )
            
            output = result.stdout.strip()
            error_output = result.stderr.strip()
            
            if result.returncode == 0:
                logger.success(f"Command executed successfully.\nSTDOUT:\n{output}")
                return {
                    "status": "success",
                    "output": output,
                    "error": False
                }
            else:
                logger.error(f"Command failed with return code {result.returncode}.\nSTDOUT:\n{output}\nSTDERR:\n{error_output}")
                return {
                    "status": "failed",
                    "output": error_output or output,
                    "error": True
                }
                
        except subprocess.TimeoutExpired:
            logger.error("Command execution timed out.")
            return {
                "status": "timeout",
                "output": "Execution timed out after 120 seconds.",
                "error": True
            }
        except Exception as e:
            logger.error(f"Execution Error: {str(e)}")
            return {
                "status": "error",
                "output": str(e),
                "error": True
            }

execution_manager = ExecutionManager()

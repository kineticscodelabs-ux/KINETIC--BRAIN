from loguru import logger
from workflows.engine import workflow_engine
from tools.registry import tool_registry

class App:
    """
    The main application core.
    Decoupled from CLI/API, allows future scalability (FastAPI, Voice, etc).
    """
    def __init__(self):
        logger.info("KINETIC-BRAIN AI Operating System Initialized.")
        
        # Explicitly load tools to trigger their @register decorators
        import tools.terminal
        import tools.filesystem
        import tools.office
        import tools.git_tool  # Registers Git Tools
        import tools.browser
        
        logger.info("Available Tools:")
        print(tool_registry.get_available_tools())
        
    def start_workflow(self, user_intent: str) -> dict:
        """Entry point for triggering an automated workflow."""
        return workflow_engine.execute(user_intent)

    def shutdown(self):
        logger.info("Shutting down KINETIC-BRAIN...")

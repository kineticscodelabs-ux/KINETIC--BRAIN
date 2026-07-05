import json
import time
import re
from loguru import logger
from typing import Dict, Any

from config.prompt_loader import PromptLoader
from llm.ollama_manager import llm_manager
from core.types import AgentRequest, AgentResponse

class BaseAgent:
    """
    Enterprise Base Agent with Lifecycle hooks, Typed models, and JSON Auto-Repair.
    """
    def __init__(self, agent_name: str, capability_needed: str):
        self.agent_name = agent_name
        self.capability_needed = capability_needed

    def initialize(self, request: AgentRequest) -> dict:
        """Lifecycle Hook 1: Setup"""
        logger.info(f"[{self.agent_name.upper()}] Initializing task: {request.task_id}")
        return PromptLoader.get_dynamic_context(request.context)

    def execute(self, request: AgentRequest, context: dict) -> AgentResponse:
        """Lifecycle Hook 2: Core Execution with LLM Retry logic"""
        logger.info(f"[{self.agent_name.upper()}] Executing...")
        start_time = time.perf_counter()
        
        system_prompt = PromptLoader.load(self.agent_name, version="v1", custom_context=context)
        
        max_retries = 2
        for attempt in range(max_retries + 1):
            prompt = f"Payload:\n{request.payload}\n\nOutput ONLY valid JSON."
            
            # If this is a retry, append instruction to fix json
            if attempt > 0:
                logger.warning(f"[{self.agent_name.upper()}] JSON Repair Attempt {attempt}")
                prompt += "\n\nCRITICAL: Your last output was invalid JSON. Ensure strict syntax, no trailing commas, escape quotes properly."
            
            response_text = llm_manager.generate(
                capability=self.capability_needed,
                prompt=prompt,
                system=system_prompt
            )

            try:
                data = self._parse_json(response_text)
                latency = time.perf_counter() - start_time
                
                PromptLoader.log_observability(
                    agent=self.agent_name,
                    model=llm_manager.current_model or "unknown",
                    duration_sec=latency,
                    tokens=0, # Add token logic later
                    tools_used=[], 
                    success=True
                )
                
                return AgentResponse(
                    success=True,
                    data=data,
                    latency=latency,
                    retries=attempt,
                    raw_response=response_text
                )
                
            except json.JSONDecodeError as e:
                logger.error(f"[{self.agent_name.upper()}] JSON Parse Error: {e}")
                if attempt == max_retries:
                    latency = time.perf_counter() - start_time
                    PromptLoader.log_observability(
                        agent=self.agent_name,
                        model=llm_manager.current_model or "unknown",
                        duration_sec=latency,
                        tokens=0,
                        tools_used=[],
                        success=False,
                        error=str(e)
                    )
                    return AgentResponse(
                        success=False,
                        data={},
                        latency=latency,
                        retries=attempt,
                        raw_response=response_text
                    )

    def cleanup(self, request: AgentRequest, response: AgentResponse):
        """Lifecycle Hook 3: Teardown"""
        logger.info(f"[{self.agent_name.upper()}] Cleanup completed for task: {request.task_id}")

    def run(self, request: AgentRequest) -> AgentResponse:
        """Main entry point orchestrating the lifecycle."""
        context = self.initialize(request)
        response = self.execute(request, context)
        self.cleanup(request, response)
        return response

    def _parse_json(self, response_text: str) -> dict:
        clean_json = response_text.strip()
        if clean_json.startswith("```json"):
            clean_json = clean_json.replace("```json", "", 1)
        if clean_json.endswith("```"):
            clean_json = clean_json[:clean_json.rfind("```")]
            
        clean_json = re.sub(r'(?<!\\)\\(?!["\\/bfnrt])', r'\\\\', clean_json.strip())
        return json.loads(clean_json)

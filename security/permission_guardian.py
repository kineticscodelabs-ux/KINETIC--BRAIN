import json
import builtins
from typing import Tuple
from pydantic import BaseModel, ValidationError
from loguru import logger

from config.prompt_loader import PromptLoader
from llm.ollama_manager import llm_manager
from security.rule_engine import RuleEngine, ThreatTier, GuardianAction
from security.audit_logger import audit_logger

class GuardianResponse(BaseModel):
    threat_level: ThreatTier
    justification: str
    action: GuardianAction

class PermissionGuardian:
    """
    Enterprise-Grade Security Firewall.
    Workflow: Rule Engine -> LLM (Advisor) -> Permission -> Audit -> Execute
    """
    def __init__(self):
        self.agent_name = "guardian"
        self.capability_needed = "reasoning"
        self.mode = "NORMAL" # Modes: SAFE (Deny all), NORMAL (Ask), FULL_ACCESS (Approve all)

    def set_mode(self, mode: str):
        valid_modes = ["SAFE", "NORMAL", "FULL_ACCESS"]
        if mode in valid_modes:
            self.mode = mode
            logger.info(f"Security Mode changed to: {self.mode}")
        else:
            logger.error(f"Invalid mode: {mode}")

    def _get_user_approval(self, command: str, justification: str) -> Tuple[bool, str]:
        """Prompts the physical user in the terminal for confirmation."""
        print(f"\n{'='*60}")
        print(f"[SECURITY GUARDIAN]: ACTION REQUIRED (Mode: {self.mode})")
        print(f"{'='*60}")
        print(f"Command:\n{command}\n")
        print(f"Justification:\n{justification}\n")
        
        while True:
            choice = builtins.input("Allow execution? (y/n/modify): ").strip().lower()
            if choice in ['y', 'yes']:
                return True, command
            elif choice in ['n', 'no']:
                return False, command
            elif choice == 'modify':
                new_command = builtins.input("Enter the modified command: ").strip()
                return True, new_command
            else:
                print("Invalid input. Please enter 'y', 'n', or 'modify'.")

    def analyze_request(self, user: str, execution_payload: str, context: dict = None) -> Tuple[bool, str]:
        """
        Orchestrates the security check.
        Returns (is_approved, command_to_execute).
        """
        logger.info("Security Guardian analyzing execution request...")
        
        # 0. Check Replay Protection (don't pester user if they just approved this)
        if audit_logger.was_executed_recently(execution_payload, seconds=30):
            logger.warning("Replay Protection triggered: Command was just approved recently. Auto-approving.")
            audit_logger.log_action(user, execution_payload, ThreatTier.TIER_3.value, True, self.mode)
            return True, execution_payload

        # 1. Sandbox Mode check
        if self.mode == "SAFE":
            logger.warning("SAFE MODE active. Auto-denying request.")
            audit_logger.log_action(user, execution_payload, "SAFE_MODE_BLOCK", False, self.mode)
            return False, execution_payload
        elif self.mode == "FULL_ACCESS":
            logger.warning("FULL_ACCESS MODE active. Auto-approving request.")
            audit_logger.log_action(user, execution_payload, "FULL_ACCESS_BYPASS", True, self.mode)
            return True, execution_payload

        # 2. Rule Engine (Deterministic Check)
        rule_result = RuleEngine.evaluate(execution_payload)
        if rule_result:
            threat_level, justification = rule_result
            logger.warning(f"Rule Engine caught dangerous command: {justification}")
            # Force user confirmation
            is_approved, final_cmd = self._get_user_approval(execution_payload, justification)
            audit_logger.log_action(user, final_cmd, threat_level.value, is_approved, self.mode)
            return is_approved, final_cmd

        # 2.5 Fast-Path for Known Safe Commands
        safe_prefixes = ["mkdir ", "cd ", "git ", "dir", "pwd", "echo ", "ls", "cat "]
        cmd_lower = execution_payload.strip().lower()
        if any(cmd_lower.startswith(prefix) for prefix in safe_prefixes):
            # Exceptions for destructive variants
            if not ("git push --force" in cmd_lower or "git clean" in cmd_lower):
                logger.success(f"Fast-path auto-approved safe command (bypassing LLM)")
                audit_logger.log_action(user, execution_payload, ThreatTier.TIER_1.value, True, self.mode)
                return True, execution_payload

        # 3. LLM Advisor
        system_prompt = PromptLoader.load(self.agent_name, version="v1", custom_context=context)
        
        # Enforce LLM timeout at 15 seconds to prevent hanging
        try:
            response_text = llm_manager.generate(
                capability=self.capability_needed,
                prompt=f"Analyze this payload:\n{execution_payload}\n\nOutput ONLY valid JSON.",
                system=system_prompt
            )
            # Failsafe if LLM times out or returns error string
            if response_text.startswith("Error:"):
                raise Exception(response_text)
                
        except Exception as e:
            logger.error(f"Guardian LLM failed or timed out: {e}")
            is_approved, final_cmd = self._get_user_approval(execution_payload, "LLM failed/timed out. Manual review required.")
            audit_logger.log_action(user, final_cmd, "UNKNOWN", is_approved, self.mode)
            return is_approved, final_cmd
            
        # 4. JSON Pydantic Parsing
        try:
            clean_json = response_text.strip()
            if clean_json.startswith("```json"):
                clean_json = clean_json.replace("```json", "", 1)
            if clean_json.endswith("```"):
                clean_json = clean_json[:clean_json.rfind("```")]
                
            # Handle model hallucination of older enum
            clean_json = clean_json.replace('"REQUIRE_CONFIRMATION"', '"CONFIRM"')
                
            analysis = GuardianResponse.model_validate_json(clean_json.strip())
            
            logger.debug(f"Guardian LLM Classification: {analysis.threat_level.value} -> {analysis.action.value}")
            
            if analysis.action == GuardianAction.AUTO_APPROVE:
                logger.success(f"Action auto-approved ({analysis.threat_level.value})")
                audit_logger.log_action(user, execution_payload, analysis.threat_level.value, True, self.mode)
                return True, execution_payload
                
            elif analysis.action == GuardianAction.DENY:
                logger.error(f"Action strictly denied by Guardian LLM. Reason: {analysis.justification}")
                audit_logger.log_action(user, execution_payload, analysis.threat_level.value, False, self.mode)
                return False, execution_payload
                
            else: # CONFIRM
                is_approved, final_cmd = self._get_user_approval(execution_payload, analysis.justification)
                audit_logger.log_action(user, final_cmd, analysis.threat_level.value, is_approved, self.mode)
                return is_approved, final_cmd
                
        except ValidationError as e:
            logger.error(f"Guardian LLM returned invalid schema: {e}")
            is_approved, final_cmd = self._get_user_approval(execution_payload, "Failed to parse LLM schema. Manual review required.")
            audit_logger.log_action(user, final_cmd, "SCHEMA_ERROR", is_approved, self.mode)
            return is_approved, final_cmd

permission_guardian = PermissionGuardian()

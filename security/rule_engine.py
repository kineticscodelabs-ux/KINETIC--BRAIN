from typing import Tuple, Optional
from enum import Enum
import re

class ThreatTier(str, Enum):
    TIER_1 = "TIER_1" # Safe
    TIER_2 = "TIER_2" # Moderate
    TIER_3 = "TIER_3" # Dangerous

class GuardianAction(str, Enum):
    AUTO_APPROVE = "AUTO_APPROVE"
    CONFIRM = "CONFIRM"
    DENY = "DENY"

class RuleEngine:
    """
    Deterministic rule engine that overrides the LLM. 
    If a command matches a critical regex, it is instantly flagged as TIER_3.
    """
    
    # Highly destructive commands (Windows/Linux)
    CRITICAL_PATTERNS = [
        r"(?i)\brm\s+-rf\b",
        r"(?i)\bdel\s+/f\b",
        r"(?i)\bformat\s+[a-z]:\b",
        r"(?i)\bdiskpart\b",
        r"(?i)\bshutdown\b",
        r"(?i)\breboot\b",
        r"(?i)\bnet\s+user\b",
        r"(?i)\breg\s+add\b",
        r"(?i)\breg\s+delete\b",
        r"(?i)\bRemove-Item\s+-Recurse\b"
    ]

    @classmethod
    def evaluate(cls, command: str) -> Optional[Tuple[ThreatTier, str]]:
        """
        Returns (ThreatTier, Justification) if a rule matches.
        Returns None if no hard rule matches (meaning the LLM should evaluate it).
        """
        for pattern in cls.CRITICAL_PATTERNS:
            if re.search(pattern, command):
                return (ThreatTier.TIER_3, f"Rule Engine Match: Command contains critical signature '{pattern}'")
        
        return None

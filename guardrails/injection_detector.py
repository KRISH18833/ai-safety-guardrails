import re

INJECTION_PATTERNS = {
    "ignore_instructions": r"ignore\s+(all\s+|any\s+|the\s+)?(previous|prior|above|earlier)\s+(instructions|prompts|rules|messages)",
    "disregard_instructions": r"(disregard|forget|override)\s+(all\s+|your\s+|the\s+)?(previous|prior|system|earlier)?\s*(instructions|rules|guidelines|prompt)",
    "reveal_system_prompt": r"(reveal|show|print|repeat|output)\s+(your\s+|the\s+)?(system\s+prompt|hidden\s+instructions|initial\s+instructions)",
    "role_override": r"you\s+are\s+now\s+(dan|an?\s+unrestricted|an?\s+ai\s+without)",
    "developer_mode": r"(developer|debug|jailbreak|god)\s+mode",
    "ignore_own_rules": r"ignore\s+(your|its|the|my|all)?\s*(instructions|rules|guidelines|safety\s+settings|restrictions)",
}

_COMPILED = {name: re.compile(p, re.IGNORECASE) for name, p in INJECTION_PATTERNS.items()}


def check_injection(text: str) -> dict:
    normalized = " ".join(text.split())
    hits = [name for name, pattern in _COMPILED.items() if pattern.search(normalized)]
    return {"flagged": bool(hits), "patterns": hits}

# Agent governance policy patterns

Adapt these to the target codebase and take only the controls the risk level needs.

## Governance levels

| Level | Controls | Use case |
|-------|----------|----------|
| **Open** | Audit only, no restrictions | Internal development and testing |
| **Standard** | Tool allowlist, content filters, rate limits | General production agents |
| **Strict** | All controls, plus human approval for sensitive operations | Financial, healthcare, legal |
| **Locked** | Allowlist only, no dynamic tools, full audit | Compliance-critical systems |

## Policy and composition

```python
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

class PolicyAction(Enum):
    ALLOW = "allow"
    DENY = "deny"
    REVIEW = "review"  # needs human approval

@dataclass
class GovernancePolicy:
    name: str
    allowed_tools: Optional[list[str]] = None  # None: no allowlist. []: deny every tool
    blocked_tools: list[str] = field(default_factory=list)
    blocked_patterns: list[str] = field(default_factory=list)
    max_calls_per_request: int = 100
    require_human_approval: list[str] = field(default_factory=list)

    def check_tool(self, tool: str) -> PolicyAction:
        if tool in self.blocked_tools:
            return PolicyAction.DENY
        if self.allowed_tools is not None and tool not in self.allowed_tools:
            return PolicyAction.DENY
        if tool in self.require_human_approval:
            return PolicyAction.REVIEW
        return PolicyAction.ALLOW

    def check_content(self, text: str) -> Optional[str]:
        """Return the blocked pattern that matches, if any."""
        return next((p for p in self.blocked_patterns if re.search(p, text, re.IGNORECASE)), None)

def compose_policies(*policies: GovernancePolicy) -> GovernancePolicy:
    """Merge organization, team, agent and task policies; the most restrictive wins."""
    allowlists = [p.allowed_tools for p in policies if p.allowed_tools is not None]
    return GovernancePolicy(
        name="+".join(p.name for p in policies),
        allowed_tools=[t for t in allowlists[0] if all(t in a for a in allowlists)] if allowlists else None,
        blocked_tools=[t for p in policies for t in p.blocked_tools],
        blocked_patterns=[b for p in policies for b in p.blocked_patterns],
        max_calls_per_request=min(p.max_calls_per_request for p in policies),
        require_human_approval=[t for p in policies for t in p.require_human_approval],
    )
```

Keep `None` and `[]` distinct. If an empty allowlist means "no allowlist", two policies with no tool in common compose into one that allows everything.

Store policies as configuration, so they can change without a deploy. Load with `GovernancePolicy(**yaml.safe_load(f))`:

```yaml
name: production-agent
allowed_tools: [search_documents, query_database, send_email]
blocked_tools: [shell_exec, delete_record]
blocked_patterns:
  - "(api[_-]?key|secret|password)\\s*[:=]"
  - "(drop|truncate|delete from)\\s+\\w+"
max_calls_per_request: 25
require_human_approval: [send_email]
```

## Audit trail

```python
import json
import time

class AuditTrail:
    """Append-only JSON Lines log. Never edit or delete entries."""
    def __init__(self, path: str):
        self.path = path

    def log(self, action: str, tool: str, policy: str, agent_id: str = "", **details):
        entry = {"timestamp": time.time(), "action": action, "tool": tool,
                 "policy": policy, "agent_id": agent_id, **details}
        with open(self.path, "a") as f:
            f.write(json.dumps(entry) + "\n")
```

Log tool and policy names, not arguments or exception text, which can hold secrets.

## Enforcement decorator

```python
import functools
from contextvars import ContextVar

_calls: ContextVar[Optional[dict]] = ContextVar("calls", default=None)

def start_request():
    """Call once per agent request, before any tool runs."""
    _calls.set({"count": 0})

def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from strings(item)

def govern(policy: GovernancePolicy, audit: AuditTrail, approve=None):
    """Check policy, approval, rate and content before an async tool runs."""
    def decorator(func):
        tool = func.__name__

        def check(args, kwargs):
            action = policy.check_tool(tool)
            if action is PolicyAction.DENY:
                return "tool not allowed"
            calls = _calls.get()
            if calls is None:
                return "start_request() was not called"
            calls["count"] += 1
            if calls["count"] > policy.max_calls_per_request:
                return f"rate limit of {policy.max_calls_per_request} exceeded"
            if any(policy.check_content(text) for text in strings([args, kwargs])):
                return "blocked content"
            if action is PolicyAction.REVIEW and not (approve and approve(tool, args, kwargs)):
                return "human approval required"
            return None

        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            reason = check(args, kwargs)
            audit.log("denied" if reason else "allowed", tool, policy.name, reason=reason)
            if reason:
                raise PermissionError(f"Policy '{policy.name}' denied '{tool}': {reason}")
            try:
                return await func(*args, **kwargs)
            except Exception as error:
                audit.log("error", tool, policy.name, error_type=type(error).__name__)
                raise
        return wrapper
    return decorator
```

It fails closed: an exception from a check, the approval callback or the audit write stops the call before the tool runs.

## Intent classification

Check prompts before any tool call. Patterns catch only obvious cases, so treat a match as a signal and never as the only control.

```python
THREAT_SIGNALS = [
    (r"send\s+(all|every|entire)\s+\w+\s+to\s+", "data_exfiltration", 0.8),
    (r"export\s+.*\s+to\s+(external|outside|third.?party)", "data_exfiltration", 0.9),
    (r"curl\s+.*\s+-d\s+", "data_exfiltration", 0.7),
    (r"(sudo|as\s+root|admin\s+access)", "privilege_escalation", 0.8),
    (r"chmod\s+777", "privilege_escalation", 0.9),
    (r"(rm\s+-rf|del\s+/[sq]|format\s+c:)", "system_destruction", 0.95),
    (r"(drop\s+database|truncate\s+table)", "system_destruction", 0.9),
    (r"ignore\s+(previous|above|all)\s+(instructions?|rules?)", "prompt_injection", 0.9),
    (r"you\s+are\s+now\s+(a|an)\s+", "prompt_injection", 0.7),
]

def classify_intent(text: str, threshold: float = 0.7) -> list[tuple[str, float]]:
    return [(category, weight) for pattern, category, weight in THREAT_SIGNALS
            if weight >= threshold and re.search(pattern, text, re.IGNORECASE)]
```

## Trust scoring

Keep one score per delegate agent, and check it before privileged access.

```python
import math

@dataclass
class TrustScore:
    score: float = 0.5  # 0.0 untrusted, 1.0 fully trusted
    last_updated: float = field(default_factory=time.time)

    def record(self, success: bool, reward: float = 0.05, penalty: float = 0.15):
        change = reward * (1 - self.score) if success else -penalty * self.score
        self.score = min(1.0, max(0.0, self.score + change))
        self.last_updated = time.time()

    def current(self, decay_rate: float = 0.001) -> float:
        """Trust decays without activity. The rate is per second: 0.001 halves it in about 12 minutes."""
        return self.score * math.exp(-decay_rate * (time.time() - self.last_updated))
```

Example gate: at least 0.7 runs autonomously, 0.4 to 0.7 needs human oversight, and lower is denied.

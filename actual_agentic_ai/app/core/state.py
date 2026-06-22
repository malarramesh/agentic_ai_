from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List


@dataclass
class AgentStep:
    name: str
    tool: str
    reason: str
    critical: bool = True
    owner: str = "supervisor"


@dataclass
class Observation:
    step: str
    status: str
    message: str
    data: Dict[str, Any] = field(default_factory=dict)
    agent: str = "supervisor"


@dataclass
class AgentRun:
    goal: str
    dry_run: bool
    started_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    plan: List[AgentStep] = field(default_factory=list)
    observations: List[Observation] = field(default_factory=list)
    final_status: str = "PENDING"
    recommendation: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "goal": self.goal,
            "dry_run": self.dry_run,
            "started_at": self.started_at,
            "final_status": self.final_status,
            "recommendation": self.recommendation,
            "plan": [step.__dict__ for step in self.plan],
            "observations": [
                {
                    "step": obs.step,
                    "status": obs.status,
                    "message": obs.message,
                    "data": obs.data,
                    "agent": obs.agent,
                }
                for obs in self.observations
            ],
        }

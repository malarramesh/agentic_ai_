from __future__ import annotations

from dataclasses import dataclass
from typing import List

from app.core.state import AgentStep


@dataclass(frozen=True)
class AgentProfile:
    name: str
    mission: str
    tools: List[str]


class SpecialistAgent:
    def __init__(self, profile: AgentProfile):
        self.profile = profile

    def can_handle(self, step: AgentStep) -> bool:
        return step.tool in self.profile.tools

    def annotate(self, step: AgentStep) -> AgentStep:
        step.owner = self.profile.name
        return step

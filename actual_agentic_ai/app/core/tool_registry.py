from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict


ToolFn = Callable[[bool], "ToolResult"]


@dataclass
class ToolResult:
    ok: bool
    message: str
    data: dict | None = None


class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, ToolFn] = {}

    def register(self, name: str, tool: ToolFn) -> None:
        self._tools[name] = tool

    def get(self, name: str) -> ToolFn:
        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name}")
        return self._tools[name]

    def names(self) -> list[str]:
        return sorted(self._tools)

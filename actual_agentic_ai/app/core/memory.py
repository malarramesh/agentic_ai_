from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


class JsonMemory:
    def __init__(self, path: str = ".agent_memory/runs.jsonl"):
        self.path = Path(path)

    def save(self, run: Dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(run, sort_keys=True) + "\n")

    def recent(self, limit: int = 5) -> List[Dict[str, Any]]:
        if not self.path.exists():
            return []
        lines = self.path.read_text(encoding="utf-8").splitlines()[-limit:]
        return [json.loads(line) for line in lines if line.strip()]

"""Shared structured memory (paper §3.3).

Consolidates exploration outcomes into compact reusable states instead of
raw interaction histories:
  verified_facts / falsified / artifacts / replay / evidence / capsules
Periodically compressed into a *state capsule* supplied back to planning.
"""
from __future__ import annotations

import json
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Literal

EntryKind = Literal["fact", "falsified", "artifact", "replay", "primitive"]


@dataclass
class MemoryEntry:
    kind: EntryKind
    stage: int                      # 1..3, stage that produced it
    route_id: str                   # originating route ("root" for planner)
    content: str                    # compact statement, never raw traces
    evidence: list[str] = field(default_factory=list)  # evidence record ids
    ts: float = field(default_factory=time.time)
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])


class SharedMemory:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.entries: list[MemoryEntry] = []
        self._load()

    # -- persistence ------------------------------------------------------
    def _file(self) -> Path:
        return self.root / "memory.json"

    def _load(self) -> None:
        if self._file().exists():
            data = json.loads(self._file().read_text())
            self.entries = [MemoryEntry(**e) for e in data]

    def _save(self) -> None:
        self._file().write_text(
            json.dumps([asdict(e) for e in self.entries], ensure_ascii=False, indent=1)
        )

    # -- write API (exposed to agents as tools) ---------------------------
    def record(
        self,
        kind: EntryKind,
        stage: int,
        route_id: str,
        content: str,
        evidence: list[str] | None = None,
    ) -> MemoryEntry:
        entry = MemoryEntry(
            kind=kind, stage=stage, route_id=route_id,
            content=content, evidence=evidence or [],
        )
        self.entries.append(entry)
        self._save()
        return entry

    # -- read API ----------------------------------------------------------
    def query(
        self,
        kinds: list[EntryKind] | None = None,
        min_stage: int = 0,
        exclude_routes: set[str] | None = None,
    ) -> list[MemoryEntry]:
        """e.g. exclude_routes=current route: facts learned by other branches."""
        out = []
        for e in self.entries:
            if e.stage < min_stage:
                continue
            if kinds and e.kind not in kinds:
                continue
            if exclude_routes and e.route_id in exclude_routes:
                continue
            out.append(e)
        return out

    def state_capsule(self, stage: int) -> str:
        """Compressed global state for the planner (paper: state capsule)."""
        if not self.enable_memory_guard():
            return ""
        lines = [f"# State capsule (through stage {stage})"]
        sections = {
            "fact": "## Verified facts",
            "falsified": "## Falsified hypotheses (do NOT retry)",
            "primitive": "## Discovered primitives",
            "artifact": "## Reusable artifacts",
            "replay": "## Replayable milestone packages",
        }
        for kind, header in sections.items():
            items = self.query(kinds=[kind], min_stage=1)
            if items:
                lines.append(header)
                lines += [f"- [{e.route_id}] {e.content}" for e in items]
        return "\n".join(lines)

    def enable_memory_guard(self) -> bool:
        # ablation hook; orchestrator flips this off for --no-memory
        return getattr(self, "_enabled", True)

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled


def memory_from_config(root: Path, enabled: bool = True) -> SharedMemory:
    mem = SharedMemory(root)
    mem.set_enabled(enabled)
    return mem

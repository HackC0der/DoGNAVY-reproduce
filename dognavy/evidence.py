"""Runtime evidence records (paper §3.2: accept progress only when
supported by runtime evidence)."""
from __future__ import annotations

import hashlib
import json
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class EvidenceRecord:
    route_id: str
    stage: int
    command: str
    output_digest: str      # short digest, not the full output
    conclusion: str         # executor's evidence-backed conclusion
    exit_code: int | None = None
    artifacts: list[str] = field(default_factory=list)  # file paths produced
    ts: float = field(default_factory=time.time)
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])

    @staticmethod
    def digest(text: str, n: int = 16) -> str:
        return hashlib.sha256(text.encode()).hexdigest()[:n]


class EvidenceLog:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.records: list[EvidenceRecord] = []
        self._load()

    def _file(self) -> Path:
        return self.root / "evidence.jsonl"

    def _load(self) -> None:
        if self._file().exists():
            for line in self._file().read_text().splitlines():
                if line.strip():
                    d = json.loads(line)
                    self.records.append(EvidenceRecord(**d))

    def add(self, **kwargs) -> EvidenceRecord:
        rec = EvidenceRecord(**kwargs)
        self.records.append(rec)
        with self._file().open("a") as f:
            f.write(json.dumps(asdict(rec), ensure_ascii=False) + "\n")
        return rec

    def for_route(self, route_id: str) -> list[EvidenceRecord]:
        return [r for r in self.records if r.route_id == route_id]

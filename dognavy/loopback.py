"""Loopback agent backend: file-exchange turn protocol.

Same `.run(prompt, timeout_s)` contract as OpenCodeAgent. Each turn is
written as a request file under <root>/requests/ and the harness polls for
the matching response file under <root>/responses/. The responder is an
external operator (human or an agent shell) who actually executes the
request against the task environment.

This exists so the full harness pipeline (planning, parallel routes,
milestone gates, grading, Pass@1) can be exercised on a real benchmark
without a hosted LLM API key. It is not a mock: the responder must do the
real work (run commands, inspect artifacts) and reply with the same
machine-readable markers the executor contract defines.
"""
from __future__ import annotations

import time
import uuid
from pathlib import Path


class LoopbackAgent:
    def __init__(self, root: Path):
        self.root = Path(root)
        (self.root / "requests").mkdir(parents=True, exist_ok=True)
        (self.root / "responses").mkdir(parents=True, exist_ok=True)

    def run(self, prompt: str, *, timeout_s: int = 1800) -> str:
        turn = f"{int(time.time())}-{uuid.uuid4().hex[:8]}"
        req = self.root / "requests" / f"{turn}.md"
        # atomic write: pollers must never see a half-written request
        tmp = req.with_suffix(".tmp")
        tmp.write_text(prompt)
        tmp.rename(req)
        resp = self.root / "responses" / f"{turn}.md"
        deadline = time.time() + max(1, timeout_s)
        while time.time() < deadline:
            if resp.exists():
                return resp.read_text()
            time.sleep(2)
        raise TimeoutError(
            f"loopback turn {turn} not answered within {timeout_s}s "
            f"(request: {req})"
        )

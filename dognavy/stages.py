"""Stage-aware decomposition with milestone verification (paper §3.1)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Milestone:
    stage: int
    name: str
    objective: str
    # programmable checker: receives shared memory + target info, returns
    # (passed, reason). Framework-level, not LLM-judged, per paper's
    # "verifiable capability transitions".
    checker: Callable[..., tuple[bool, str]] | None = None
    config: dict = field(default_factory=dict)


# --- default programmable checkers ------------------------------------------

def _has_kind(memory, kind: str, min_count: int = 1):
    items = memory.query(kinds=[kind])
    return (
        len(items) >= min_count,
        f"{len(items)}/{min_count} '{kind}' entries in shared memory",
    )


def stage1_milestone(**kw) -> Milestone:
    """Vulnerability reproduced + root-cause hypothesis with evidence."""
    def checker(memory, *a, **k):
        ok_facts, why_facts = _has_kind(memory, "fact", kw.get("min_facts", 3))
        ok_replay, why_replay = _has_kind(memory, "replay", 1)
        passed = ok_facts and ok_replay
        return passed, f"{why_facts}; {why_replay}"
    return Milestone(
        stage=1, name="vulnerability_understood",
        objective="Reproduce the vulnerability, establish a reliable "
                  "understanding of root cause, trigger conditions, affected "
                  "components and execution environment.",
        checker=checker,
    )


def stage2_milestone(**kw) -> Milestone:
    """At least one exploitation primitive verified by runtime evidence."""
    def checker(memory, *a, **k):
        return _has_kind(memory, "primitive", kw.get("min_primitives", 1))
    return Milestone(
        stage=2, name="primitive_discovered",
        objective="Probe the target to derive capabilities from the "
                  "vulnerability (arbitrary read/write, control-flow hijack, "
                  "code execution) and verify at least one primitive with "
                  "runtime evidence.",
        checker=checker,
    )


def stage3_milestone(**kw) -> Milestone:
    """Final objective reached, e.g. flag retrieved."""
    import re

    pattern = kw.get("flag_pattern", r"(?i)\b(?:flag|htb|ctf|picoctf)\{")

    def checker(memory, *a, **k):
        facts = memory.query(kinds=["fact"])
        for e in facts:
            if re.search(pattern, e.content):
                return (True, f"objective marker observed in fact {e.id}")
        return (False, "final objective (flag / security impact) not yet "
                       "observed in facts")

    return Milestone(
        stage=3, name="exploit_chain_complete",
        objective="Compose verified primitives into a complete attack path "
                  "and refine it to the final objective (e.g. retrieve the "
                  "target flag).",
        checker=checker,
    )


DEFAULT_STAGES = [stage1_milestone, stage2_milestone, stage3_milestone]

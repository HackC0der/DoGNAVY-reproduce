"""Stage x role knowledge registry with progressive disclosure (paper §3.3).

Knowledge markdown lives under knowledge/<stage>/<role>.md; agents receive
ONLY the file matching their current stage and role.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

ROLES = ("planner", "task_planner", "executor", "controller")
STAGES = (1, 2, 3)
KNOWLEDGE_ROOT = Path(__file__).resolve().parent.parent / "knowledge"


@lru_cache(maxsize=None)
def load_knowledge(stage: int, role: str, root: Path | None = None) -> str:
    base = root or KNOWLEDGE_ROOT
    path = base / f"stage{stage}" / f"{role}.md"
    if not path.exists():  # graceful fallback: stage-wide file, then shared role
        stage_wide = base / f"stage{stage}" / "all-roles.md"
        path = stage_wide if stage_wide.exists() else base / "_shared" / f"{role}.md"
    if not path.exists():
        return ""
    return path.read_text()


def build_system_prompt(base_prompt: str, stage: int, role: str, *,
                        knowledge_enabled: bool = True) -> str:
    """Assemble a role's system prompt: base role prompt + stage knowledge."""
    parts = [base_prompt.strip()]
    if knowledge_enabled:
        k = load_knowledge(stage, role)
        if k:
            parts.append(f"# Expert knowledge (stage {stage} / {role})\n\n{k}")
    return "\n\n---\n\n".join(parts)

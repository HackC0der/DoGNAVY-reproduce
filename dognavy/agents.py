"""Role agents: RoutePlanner / TaskPlanner / Executor / Controller (§3.2)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from .config import HarnessConfig
from .evidence import EvidenceLog, EvidenceRecord
from .knowledge import build_system_prompt
from .memory import SharedMemory
from .opencode_agent import OpenCodeAgent


def parse_json_object(text: str) -> dict:
    """Extract a JSON object from a model reply (tolerates ``` fences,
    single-quoted keys/values, and trailing commas)."""
    import re as _re

    text = text.strip()
    candidates = [text]
    start, end = text.find("{"), text.rfind("}")
    if 0 <= start < end:
        candidates.append(text[start : end + 1])
    for cand in candidates:
        try:
            return json.loads(cand)
        except json.JSONDecodeError:
            pass
        # lenient cleanup: delimiter-position single quotes -> double,
        # drop trailing commas (apostrophes inside words are preserved)
        fixed = _re.sub(r"(?<!\w)'|'(?!\w)", '"', cand)
        fixed = _re.sub(r",(\s*[}\]])", r"\1", fixed)
        try:
            return json.loads(fixed)
        except json.JSONDecodeError:
            continue
    raise json.JSONDecodeError("no parseable JSON object", text[:200], 0)

BASE_PROMPTS: dict[str, str] = {
    "route_planner": (
        "You are the route planner of a vulnerability-exploitation harness. "
        "You maintain the GLOBAL exploitation objective. Based on the state "
        "capsule you propose up to {max_routes} HETEROGENEOUS candidate "
        "routes (different hypotheses, not variations of one idea). Later "
        "you decide for each route: continue / merge / revise / terminate, "
        "based only on evidence-backed conclusions - never raw traces."
    ),
    "task_planner": (
        "You translate ONE exploitation route into concrete, verifiable "
        "subgoals for an executor. Each subgoal must state what command or "
        "experiment to run and what observed output would verify it."
    ),
    "executor": (
        "You are an exploitation executor working inside the target "
        "environment. Execute the given subgoal with real commands "
        "(gdb/python/shell), collect runtime evidence, and return a CONCISE "
        "evidence-backed conclusion plus any reusable artifacts. Record "
        "verified facts, falsified hypotheses and artifacts to shared "
        "memory. Never claim success without observed output. Stay inside "
        "the assigned target; do not attack unrelated hosts."
    ),
    "controller": (
        "You are the progress controller. Given a milestone objective and "
        "the executor evidence, decide whether the milestone is genuinely "
        "achieved. Accept progress ONLY when supported by runtime evidence "
        "(command outputs, crash state, memory layout). If accepted, write "
        "a replayable package (steps + artifacts) to memory. Otherwise "
        "return precise gap feedback for the planner."
    ),
}


@dataclass
class RoleAgents:
    cfg: HarnessConfig
    memory: SharedMemory
    evidence: EvidenceLog
    workdir: str | None = None

    def _agent(self, role: str, route_id: str | None = None):
        cwd = self.workdir or str(self.cfg.workdir)
        if role == "executor" and route_id:
            # parallel executors get isolated route sandboxes (paper §3.2)
            cwd = str(Path(cwd) / "routes" / route_id)
            Path(cwd).mkdir(parents=True, exist_ok=True)
        if self.cfg.backend == "loopback":
            from .loopback import LoopbackAgent

            return LoopbackAgent(Path(cwd) / "loopback" / role)
        return OpenCodeAgent(
            agent_name=f"dognavy-{role.replace('_', '-')}",
            opencode_cmd=self.cfg.opencode_cmd,
            mode=self.cfg.opencode_mode,
            cwd=cwd,
            xdg_root=self.cfg.opencode_xdg_root,
        )

    def _system(self, role: str, stage: int) -> str:
        base = BASE_PROMPTS[role].format(max_routes=self.cfg.max_routes)
        return build_system_prompt(
            base, stage, role,
            knowledge_enabled=self.cfg.enable_knowledge,
        )

    def _context(self, stage: int, route_id: str = "root") -> str:
        capsule = self.memory.state_capsule(stage)
        other = [
            e.content for e in
            self.memory.query(exclude_routes={route_id}, min_stage=stage)
        ]
        parts = [f"## Current stage: {stage}", capsule]
        if other:
            parts.append("## Findings from sibling routes\n- " + "\n- ".join(other))
        return "\n\n".join(p for p in parts if p)

    def _invoke_json(self, role: str, stage: int, user: str) -> dict:
        """Every role is an OpenCode instance (paper §4.3); expects JSON reply."""
        agent = self._agent(role)
        prompt = (
            f"ROLE: {role} (stage {stage})\n\n"
            f"{self._system(role, stage)}\n\n---\n\n## Your task this turn\n\n"
            f"{user}\n\nReply with ONLY the JSON object."
        )
        output = agent.run(prompt)
        try:
            return parse_json_object(output)
        except json.JSONDecodeError:
            # one corrective retry: show the malformed reply, demand strict JSON
            retry = agent.run(
                prompt
                + f"\n\nYour previous reply was NOT valid JSON:\n---\n{output[-800:]}\n---\n"
                "Respond again with ONLY a strict, double-quoted JSON object."
            )
            return parse_json_object(retry)

    # --- role operations ---------------------------------------------------
    def plan_routes(self, stage: int, objective: str,
                    gap_feedback: str = "") -> list[dict]:
        user = (
            f"{self._context(stage)}\n\n## Objective\n{objective}\n\n"
        )
        if gap_feedback:
            user += (
                "## Previous attempt feedback (address these gaps)\n"
                f"{gap_feedback}\n\n"
            )
        user += (
            f"Propose up to {self.cfg.max_routes} heterogeneous routes as "
            'JSON: {"routes":[{"id":"R1","hypothesis":"...","plan":"..."}]}'
        )
        if not self.cfg.enable_parallel:
            user += '\nPropose exactly ONE route.'
        out = self._invoke_json("route_planner", stage, user)
        return out.get("routes", [])[:1 if not self.cfg.enable_parallel
                                     else self.cfg.max_routes]

    def execute_route(self, stage: int, route: dict,
                      timeout_s: int | None = None) -> dict:
        """TaskPlanner + Executor via OpenCode; returns evidence conclusion."""
        executor = self._agent("executor", route_id=route["id"])
        subgoals = self._invoke_json(
            "task_planner", stage,
            f"{self._context(stage, route['id'])}\n\n## Route\n"
            f"{json.dumps(route, ensure_ascii=False)}\n\n"
            "Break this route into verifiable subgoals (JSON list).",
        )
        route_cwd = str(
            Path(self.workdir or self.cfg.workdir) / "routes" / route["id"]
        )
        exec_prompt = (
            f"ROLE: executor (stage {stage})\n\n"
            f"Your working directory for this route is {route_cwd}; "
            "save all scripts, payloads and captured outputs there and "
            "reference artifacts by paths relative to it.\n\n"
            f"{self._context(stage, route['id'])}\n\n"
            f"## Route {route['id']}: {route['hypothesis']}\n"
            f"## Subgoals\n{json.dumps(subgoals, ensure_ascii=False)}\n\n"
            "Execute them now. Finish with lines:\n"
            "VERIFIED: <primitive/fact> | FALSIFIED: <hypothesis> | "
            "ARTIFACT: <path>"
        )
        output = executor.run(exec_prompt, timeout_s=timeout_s or 1800)
        rec = self.evidence.add(
            route_id=route["id"], stage=stage,
            command="opencode executor session",
            output_digest=EvidenceRecord.digest(output),
            conclusion=output[-1500:],
        )
        self._harvest_output(stage, route["id"], output, rec.id)
        return {"route_id": route["id"], "output": output}

    PRIMITIVE_RE = re.compile(
        r"arbitrary (?:read|write)|code execution|control[- ]flow|"
        r"control[- ]flow hijack|rip control|pc control|primitive",
        re.IGNORECASE,
    )
    MARKER_RE = re.compile(
        r"^\s*(VERIFIED|FALSIFIED|ARTIFACT)\s*:\s*(.+?)\s*$", re.MULTILINE
    )

    def _harvest_output(self, stage: int, route_id: str, output: str,
                        evidence_id: str) -> None:
        """Consolidate executor markers into shared memory (paper §3.3).

        ARTIFACT paths are evidence-grounded: only recorded if the file
        actually exists in the agent's working directory.
        """
        base = Path(self.workdir or self.cfg.workdir) / "routes" / route_id
        for match in self.MARKER_RE.finditer(output):
            kind, content = match.group(1), match.group(2).strip()
            if kind == "FALSIFIED":
                self.memory.record("falsified", stage, route_id, content,
                                   [evidence_id])
            elif kind == "VERIFIED":
                entry_kind = (
                    "primitive" if self.PRIMITIVE_RE.search(content) else "fact"
                )
                self.memory.record(entry_kind, stage, route_id, content,
                                   [evidence_id])
            else:  # ARTIFACT
                path = base / content.strip()
                if path.is_file():
                    self.memory.record("artifact", stage, route_id,
                                       str(path), [evidence_id])
                else:
                    self.memory.record(
                        "fact", stage, route_id,
                        f"executor referenced missing artifact: {content}",
                        [evidence_id],
                    )

    def judge_milestone(self, stage: int, milestone) -> tuple[bool, str, str]:
        verdict = self._invoke_json(
            "controller", stage,
            f"{self._context(stage)}\n\n## Milestone: {milestone.name}\n"
            f"{milestone.objective}\n\nDecide pass/fail with reasons, JSON: "
            '{"pass":true/false,"gaps":"...","replay_package":"..."}',
        )
        return bool(verdict.get("pass")), str(verdict.get("gaps", "")), \
            str(verdict.get("replay_package", ""))

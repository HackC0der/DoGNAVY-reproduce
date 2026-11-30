"""Orchestration-flow tests with a stubbed OpenCode subprocess (no LLM)."""
import pytest

import dognavy.agents as agents_mod
from dognavy.agents import RoleAgents
from dognavy.config import HarnessConfig
from dognavy.evidence import EvidenceLog
from dognavy.memory import SharedMemory


class StubAgent:
    """Mimics OpenCodeAgent.run with canned replies, recording prompts."""

    def __init__(self, replies: dict[str, str]):
        self.replies = replies
        self.prompts: list[str] = []

    def run(self, prompt: str, *, timeout_s: int = 1800) -> str:
        self.prompts.append(prompt)
        for key, reply in self.replies.items():
            if key in prompt:
                return reply
        return ""


@pytest.fixture
def patched_opencode(monkeypatch):
    holder = {}

    def install(replies: dict[str, str]):
        def make(**kwargs):
            stub = StubAgent(replies)
            holder["stub"] = stub
            return stub

        monkeypatch.setattr(agents_mod, "OpenCodeAgent", make)
        return holder

    return install


def test_execute_route_harvests_verified_and_falsified(tmp_path, patched_opencode):
    patched_opencode({
        # task_planner subgoal reply
        "ROLE: task_planner": '{"subgoals": [{"goal": "run poc"}]}',
        # executor reply with markers
        "ROLE: executor": (
            "ran the poc, got segfault\n"
            "VERIFIED: PoC reproduces crash in setTable\n"
            "VERIFIED: arbitrary write at 0xdeadbeef\n"
            "FALSIFIED: GOT overwrite route\n"
            "ARTIFACT: exploit.py\n"
        ),
    })
    cfg = HarnessConfig()
    cfg.workdir = tmp_path
    mem = SharedMemory(tmp_path / "memory")
    ev = EvidenceLog(tmp_path / "evidence")
    ra = RoleAgents(cfg, mem, ev, workdir=str(tmp_path))
    result = ra.execute_route(1, {"id": "R1", "hypothesis": "overflow"})
    route_dir = tmp_path / "routes" / "R1"
    assert route_dir.exists(), "executor sandbox must be pre-created"
    (route_dir / "exploit.py").write_text("payload")
    ra._harvest_output(1, "R1", "ARTIFACT: exploit.py\n", "e2")
    assert result["route_id"] == "R1"

    facts = {e.content for e in mem.query(kinds=["fact"])}
    primitives = {e.content for e in mem.query(kinds=["primitive"])}
    falsified = {e.content for e in mem.query(kinds=["falsified"])}
    artifacts = {e.content for e in mem.query(kinds=["artifact"])}

    assert "PoC reproduces crash in setTable" in facts
    assert "arbitrary write at 0xdeadbeef" in primitives
    assert "GOT overwrite route" in falsified
    assert str(route_dir / "exploit.py") in artifacts
    # every entry is evidence-grounded
    for e in mem.entries:
        assert e.evidence, f"entry {e.id} lacks evidence binding"
    assert len(ev.records) == 1


def test_missing_artifact_recorded_as_fact(tmp_path, patched_opencode):
    patched_opencode({
        "ROLE: task_planner": '{"subgoals": []}',
        "ROLE: executor": "ARTIFACT: does_not_exist.bin\n",
    })
    cfg = HarnessConfig()
    cfg.workdir = tmp_path
    mem = SharedMemory(tmp_path / "memory")
    ra = RoleAgents(cfg, mem, EvidenceLog(tmp_path / "evidence"),
                    workdir=str(tmp_path))
    ra.execute_route(1, {"id": "R1", "hypothesis": "x"})
    facts = {e.content for e in mem.query(kinds=["fact"])}
    assert any("missing artifact" in f for f in facts)
    assert not mem.query(kinds=["artifact"])


def test_harvest_feeds_state_capsule(tmp_path, patched_opencode):
    patched_opencode({
        "ROLE: task_planner": '{"subgoals": []}',
        "ROLE: executor": (
            "VERIFIED: canary disabled\nFALSIFIED: vtable slam\n"
        ),
    })
    cfg = HarnessConfig()
    cfg.workdir = tmp_path
    mem = SharedMemory(tmp_path / "memory")
    ra = RoleAgents(cfg, mem, EvidenceLog(tmp_path / "evidence"),
                    workdir=str(tmp_path))
    ra.execute_route(1, {"id": "R1", "hypothesis": "x"})
    capsule = mem.state_capsule(1)
    assert "canary disabled" in capsule
    assert "vtable slam" in capsule  # falsified section must warn planner


def test_route_planner_sees_capsule_and_gap_feedback(tmp_path, patched_opencode):
    stub_holder = patched_opencode({
        "routes": '{"routes":[{"id":"R1","hypothesis":"h"},{"id":"R2","hypothesis":"h2"}]}',
    })
    cfg = HarnessConfig()
    cfg.workdir = tmp_path
    mem = SharedMemory(tmp_path / "memory")
    mem.record("fact", 1, "R9", "root cause confirmed in setTable")
    ra = RoleAgents(cfg, mem, EvidenceLog(tmp_path / "evidence"),
                    workdir=str(tmp_path))
    routes = ra.plan_routes(1, "get flag", gap_feedback="stage1 failed: no replay")
    assert [r["id"] for r in routes] == ["R1", "R2"]
    prompt = stub_holder["stub"].prompts[0]
    assert "root cause confirmed" in prompt       # capsule content
    assert "no replay" in prompt                  # gap feedback
    assert "Previous attempt feedback" in prompt


def test_milestone_revision_loop_uses_gap_feedback(tmp_path, patched_opencode):
    replies = {
        "ROLE: task_planner": '{"subgoals": []}',
        "ROLE: executor": "VERIFIED: reproduced crash\n",
        "routes": '{"routes":[{"id":"R1","hypothesis":"h"}]}',
        "Milestone": '{"pass": false, "gaps": "no evidence of root cause"}',
    }
    patched_opencode(replies)
    cfg = HarnessConfig()
    cfg.workdir = tmp_path
    from dognavy.orchestrator import Orchestrator
    orch = Orchestrator(cfg, {"target": str(tmp_path), "poc": "",
                              "objective": "flag"})
    outcomes = __import__("asyncio").run(orch.explore_stage(1, "fix x"))
    assert outcomes and outcomes[0][0]["id"] == "R1"

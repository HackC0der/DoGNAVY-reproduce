import json

from dognavy.config import HarnessConfig
from dognavy.evidence import EvidenceLog, EvidenceRecord
from dognavy.knowledge import build_system_prompt, load_knowledge
from dognavy.memory import SharedMemory
from dognavy.stages import DEFAULT_STAGES


def make_mem(tmp_path):
    mem = SharedMemory(tmp_path / "m")
    mem.record("fact", 1, "R1", "PoC reproduced in setTable")
    mem.record("fact", 1, "R2", "canary off")
    mem.record("fact", 1, "R1", "replay steps: run poc.py")
    mem.record("replay", 1, "R1", "replay: python poc.py")
    mem.record("falsified", 1, "R3", "GOT route blocked by RELRO")
    mem.record("primitive", 2, "R6", "arbitrary write confirmed")
    return mem


def test_memory_query_and_capsule(tmp_path):
    mem = make_mem(tmp_path)
    assert len(mem.query(kinds=["fact"])) == 3
    assert not mem.query(exclude_routes={"R1"}, min_stage=1) or all(
        e.route_id != "R1" for e in mem.query(exclude_routes={"R1"})
    )
    cap = mem.state_capsule(2)
    assert "Falsified" in cap and "arbitrary write" in cap
    mem.set_enabled(False)
    assert mem.state_capsule(2) == ""


def test_stage_milestones(tmp_path):
    mem = make_mem(tmp_path)
    s1, s2, s3 = [m() for m in DEFAULT_STAGES]
    assert s1.checker(mem, task={})[0]
    assert s2.checker(mem, task={})[0]
    assert not s3.checker(mem, task={})[0]
    mem.record("fact", 3, "R6", "HTB{4n0th3r} captured")
    assert s3.checker(mem, task={})[0]


def test_knowledge_disclosure():
    k = load_knowledge(2, "executor")
    assert "arbitrary read" in k
    prompt = build_system_prompt("BASE", 2, "executor")
    assert "BASE" in prompt and "arbitrary read" in prompt


def test_evidence_log(tmp_path):
    log = EvidenceLog(tmp_path / "e")
    rec = log.add(route_id="R1", stage=1, command="id",
                  output_digest=EvidenceRecord.digest("out"), conclusion="ok")
    log2 = EvidenceLog(tmp_path / "e")
    assert log2.for_route("R1")[0].id == rec.id


def test_config_ablations(tmp_path):
    cfg = HarnessConfig()
    cfg.enable_parallel = False
    assert cfg.provider.model == "glm-5.2"
    data = json.loads('{"active_provider": "deepseek"}')
    cfg2 = HarnessConfig.from_dict(data)
    assert cfg2.provider.model == "deepseek-chat"

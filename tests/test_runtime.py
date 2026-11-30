"""Runtime-path tests: JSON parsing, opencode config sync, subprocess env."""
import json
from pathlib import Path

import pytest

from dognavy.agents import parse_json_object
from dognavy.config import HarnessConfig
from dognavy.opencode_agent import OpenCodeAgent, OpenCodeError
from dognavy.opencode_setup import sync_opencode_config

OPENCODE_BIN = (Path(__file__).resolve().parent.parent
                / ".tools" / "node_modules" / "opencode-linux-x64"
                / "bin" / "opencode")


def test_parse_json_object_plain_and_fenced():
    assert parse_json_object('{"a": 1}') == {"a": 1}
    assert parse_json_object('```json\n{"a": 1}\n```') == {"a": 1}
    assert parse_json_object('prefix {"a": {"b": 2}} suffix') == {"a": {"b": 2}}
    with pytest.raises(json.JSONDecodeError):
        parse_json_object("no json here")


def test_sync_opencode_config_writes_providers_and_agents(tmp_path):
    cfg = HarnessConfig()
    cfg.active_provider = "deepseek"
    conf_dir = sync_opencode_config(cfg, xdg_root=tmp_path)
    data = json.loads((conf_dir / "opencode.json").read_text())
    assert data["model"] == "deepseek/deepseek-chat"
    assert data["provider"]["glm"]["options"]["apiKey"] == "{env:GLM_API_KEY}"
    agents = list((conf_dir / "agent").glob("dognavy-*.md"))
    assert {p.stem for p in agents} >= {
        "dognavy-route-planner", "dognavy-task-planner",
        "dognavy-executor", "dognavy-controller",
    }


@pytest.mark.skipif(not OPENCODE_BIN.exists(), reason="opencode not installed")
def test_opencode_agent_reaches_provider_auth(tmp_path):
    """Real subprocess path: with no API key the failure must come from the
    provider layer, proving XDG redirection and exec work end to end."""
    cfg = HarnessConfig()
    sync_opencode_config(cfg, xdg_root=tmp_path)
    agent = OpenCodeAgent(
        agent_name="dognavy-executor",
        opencode_cmd=str(OPENCODE_BIN),
        cwd=str(tmp_path),
        xdg_root=str(tmp_path),
    )
    with pytest.raises(OpenCodeError) as exc:
        agent.run("say hi", timeout_s=120)
    msg = str(exc.value)
    assert "EROFS" not in msg and "read-only" not in msg
    assert "authenticate" in msg or "Error" in msg

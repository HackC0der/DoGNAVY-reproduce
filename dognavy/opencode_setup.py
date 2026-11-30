"""Generate OpenCode's provider config + agent definitions from HarnessConfig.

This is the single consumer of ProviderConfig: it materializes
  <xdg_root>/config/opencode/opencode.json   (providers, default model)
  <xdg_root>/config/opencode/agent/dognavy-*.md
so every role agent runs on OpenCode with the configured backbone.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from .config import HarnessConfig

AGENT_DEF_SOURCE = Path(__file__).resolve().parent.parent / "opencode"


def sync_opencode_config(cfg: HarnessConfig, xdg_root: Path | None = None,
                         agent_source: Path | None = None) -> Path:
    root = Path(xdg_root or cfg.opencode_xdg_root)
    conf_dir = root / "config" / "opencode"
    agent_dir = conf_dir / "agent"
    agent_dir.mkdir(parents=True, exist_ok=True)

    active = cfg.provider
    providers = {}
    for p in cfg.providers.values():
        providers[p.name] = {
            "npm": "@ai-sdk/openai-compatible",
            "name": p.name,
            "options": {
                "baseURL": p.base_url,
                "apiKey": "{env:" + p.api_key_env + "}",
            },
            "models": {p.model: {}},
        }

    opencode_json = {
        "$schema": "https://opencode.ai/config.json",
        "provider": providers,
        "model": f"{active.name}/{active.model}",
        # headless benchmark runs cannot answer permission prompts; the
        # executor is already constrained to the task workdir by its prompt
        "permission": {
            "*": "allow",
            "external_directory": "allow",
            "doom_loop": "allow",
        },
        "autoshare": False,
        "autoupdate": False,
    }
    (conf_dir / "opencode.json").write_text(
        json.dumps(opencode_json, indent=2)
    )

    src = Path(agent_source or AGENT_DEF_SOURCE)
    for md in src.glob("agent-*.md"):
        name = md.stem.removeprefix("agent-")
        shutil.copy(md, agent_dir / f"dognavy-{name}.md")
    return conf_dir

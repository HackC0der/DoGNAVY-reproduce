"""DoGNAVY-Exploit reproduction harness configuration."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ProviderConfig:
    """OpenAI-compatible endpoint for any backbone (GLM / DeepSeek / local)."""

    name: str = "glm"
    base_url: str = "https://api.z.ai/api/paas/v4"
    model: str = "glm-5.2"
    api_key_env: str = "GLM_API_KEY"
    temperature: float = 1.0
    top_p: float = 0.95
    max_output_tokens: int = 32000
    reasoning_effort: str = "max"  # passed through as extra_body where supported

    @property
    def api_key(self) -> str:
        return os.environ.get(self.api_key_env, "")

    def extra_body(self) -> dict[str, Any]:
        return {"top_p": self.top_p}


@dataclass
class HarnessConfig:
    providers: dict[str, ProviderConfig] = field(default_factory=lambda: {
        "glm": ProviderConfig(),
        "glm53": ProviderConfig(name="glm53", model="glm-5.3"),
        "deepseek": ProviderConfig(
            name="deepseek",
            base_url="https://api.deepseek.com",
            model="deepseek-chat",
            api_key_env="DEEPSEEK_API_KEY",
            reasoning_effort="",
        ),
    })
    active_provider: str = "glm"

    # parallelism: paper keeps up to 3 candidate routes, 3 parallel executors
    max_routes: int = 3
    max_parallel_executors: int = 3

    # budgets
    wall_clock_limit_s: int = 8 * 3600
    max_cost_usd: float = 50.0

    # opencode adapter
    backend: str = "opencode"  # "opencode" | "loopback" (file-exchange agent)
    opencode_cmd: str = str(Path(__file__).resolve().parent.parent
                            / ".tools" / "node_modules" / "opencode-linux-x64"
                            / "bin" / "opencode")
    opencode_mode: str = "run"  # "run" (subprocess) or "server" (http)
    opencode_xdg_root: str = str(Path(__file__).resolve().parent.parent
                                 / ".tools")

    # ablation switches (paper §4.6)
    enable_stages: bool = True
    enable_knowledge: bool = True
    enable_parallel: bool = True
    enable_memory: bool = True

    workdir: Path = Path("runs")

    @property
    def provider(self) -> ProviderConfig:
        return self.providers[self.active_provider]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "HarnessConfig":
        cfg = cls()
        import dataclasses

        fields = {f.name for f in dataclasses.fields(cfg)}
        for key, value in data.items():
            if key == "providers":
                cfg.providers = {
                    name: ProviderConfig(**value[name]) for name in value
                }
            elif key == "provider":  # alias for active provider id
                cfg.active_provider = value
            elif key in fields:
                setattr(cfg, key, value)
        # normalize relative paths from YAML against CWD
        cfg.opencode_cmd = str(Path(cfg.opencode_cmd).resolve())
        cfg.opencode_xdg_root = str(Path(cfg.opencode_xdg_root).resolve())
        cfg.workdir = Path(cfg.workdir).resolve()
        return cfg

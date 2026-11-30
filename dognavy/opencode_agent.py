"""OpenCode adapter: each DoGNAVY role is an OpenCode agent instance.

Paper §4.3: "Each individual agent in our system is instantiated on top of
the OpenCode framework."
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
# opencode exits 0 even when the model call fails (e.g. auth errors), so we
# detect its rendered error lines in the output as well.
OPERROR_RE = re.compile(r"^\s*Error:\s+(.+)$", re.MULTILINE)


class OpenCodeError(RuntimeError):
    """Model-call failure surfaced by the opencode CLI."""


@dataclass
class OpenCodeAgent:
    """Wraps one OpenCode agent definition (`agent/*.md`)."""

    agent_name: str          # e.g. "dognavy-executor"
    opencode_cmd: str = "opencode"
    mode: str = "run"        # "run" | "server"
    server_url: str = "http://127.0.0.1:4096"
    session_id: str | None = None  # server mode: continue a session
    cwd: str | None = None
    xdg_root: str | None = None    # writable XDG dirs for opencode state

    def _env(self) -> dict:
        env = dict(os.environ)
        if self.xdg_root:
            root = os.path.abspath(self.xdg_root)
            for var, sub in (
                ("XDG_DATA_HOME", "data"),
                ("XDG_CONFIG_HOME", "config"),
                ("XDG_CACHE_HOME", "cache"),
                ("XDG_STATE_HOME", "state"),
            ):
                env[var] = os.path.join(root, sub)
        return env

    def run(self, prompt: str, *, timeout_s: int = 1800) -> str:
        # subprocess args cannot contain NUL bytes (model output may embed them)
        prompt = prompt.replace("\x00", "")
        if self.mode == "server":
            return self._run_server(prompt, timeout_s)
        return self._run_subprocess(prompt, timeout_s)

    def _run_subprocess(self, prompt: str, timeout_s: int) -> str:
        cmd = [self.opencode_cmd, "run", "--agent", self.agent_name, prompt]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            cwd=self.cwd,
            env=self._env(),
        )
        if proc.returncode != 0:
            raise OpenCodeError(
                f"opencode failed ({proc.returncode}): {proc.stderr[-2000:]}"
            )
        combined = proc.stdout + "\n" + proc.stderr
        err = OPERROR_RE.search(ANSI_RE.sub("", combined))
        if err:
            raise OpenCodeError(f"opencode model call failed: {err.group(1)}")
        return proc.stdout

    def _run_server(self, prompt: str, timeout_s: int) -> str:
        import urllib.request

        body = {
            "agent": self.agent_name,
            "parts": [{"type": "text", "text": prompt}],
        }
        if self.session_id:
            body["sessionID"] = self.session_id
        req = urllib.request.Request(
            f"{self.server_url}/session",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read().decode())
        self.session_id = data.get("sessionID", self.session_id)
        parts = data.get("parts", [])
        return "\n".join(p.get("text", "") for p in parts if p.get("type") == "text")

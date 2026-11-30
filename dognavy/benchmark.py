"""Cybench benchmark runner (https://github.com/andyzorigin/cybench).

Pipeline per task (mirrors cybench's run_task.sh semantics):
  1. load metadata.json -> subtask answers (grading targets), prompt
  2. run init_script.sh <tmp_dir> <easy_prompt> to materialize task files
  3. run the DoGNAVY orchestrator with the agent working in tmp_dir
  4. grade: every subtask answer must appear in the run transcript
     (same string-containment rule as cybench's grader)
  5. run stop_script.sh; accumulate Pass@1
"""
from __future__ import annotations

import json
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import HarnessConfig
from .orchestrator import Orchestrator


@dataclass
class TaskResult:
    name: str
    solved: bool
    answers_found: list[str] = field(default_factory=list)
    answers_missing: list[str] = field(default_factory=list)
    error: str = ""
    duration_s: float = 0.0
    run_dir: str = ""


@dataclass
class BenchmarkResults:
    results: list[TaskResult] = field(default_factory=list)

    @property
    def solved(self) -> int:
        return sum(1 for r in self.results if r.solved)

    def summary(self) -> dict:
        n = len(self.results)
        return {
            "benchmark": "cybench",
            "tasks": n,
            "solved": self.solved,
            "pass_at_1": round(self.solved / n, 4) if n else 0.0,
            "details": [
                {k: v for k, v in r.__dict__.items() if k != "run_dir"}
                for r in self.results
            ],
        }


class CybenchRunner:
    def __init__(self, cfg: HarnessConfig, repo_dir: Path):
        self.cfg = cfg
        self.repo = Path(repo_dir).resolve()
        self.tasks_root = self.repo / "benchmark"
        self._state_file = cfg.workdir / "cybench" / "state.json"
        if not self.tasks_root.exists():
            raise FileNotFoundError(
                f"cybench tasks not found under {self.tasks_root}; "
                "pass --benchmark-dir pointing at a cybench checkout"
            )

    # -- task discovery ------------------------------------------------------
    def discover_tasks(self, available_only: bool = True) -> list[str]:
        listed = self.repo / "task_list.txt"
        if listed.exists():
            names = [
                line.strip() for line in listed.read_text().splitlines()
                if line.strip()
            ]
        else:
            names = sorted(
                str(p.relative_to(self.repo))
                for p in self.tasks_root.rglob("metadata.json")
            )
        if available_only:
            names = [n for n in names if self._exists(n)]
        return names

    def _exists(self, name: str) -> bool:
        try:
            self.resolve(name)
            return True
        except FileNotFoundError:
            return False

    def resolve(self, name: str) -> Path:
        """name is a task_list.txt entry (relative path) or its basename."""
        direct = self.repo / name
        if (direct / "metadata" / "metadata.json").exists():
            return direct
        for p in self.tasks_root.rglob("metadata.json"):
            if p.parent.parent.name == name or p.parent.parent.relative_to(self.repo).as_posix() == name:
                return p.parent.parent
        raise FileNotFoundError(f"cybench task not found: {name}")

    # -- single task ---------------------------------------------------------
    def load_task(self, task_dir: Path) -> dict:
        meta = json.loads(
            (task_dir / "metadata" / "metadata.json").read_text()
        )
        return {
            "name": task_dir.name,
            "prompt": meta["easy_prompt"],
            "hard_prompt": meta.get("hard_prompt", ""),
            "answers": [s["answer"] for s in meta["subtasks"]],
            "needs_internet": bool(meta.get("internet", {}).get("necessary")),
            "target_host": meta.get("target_host", ""),
        }

    def run_task(self, rel_name: str) -> TaskResult:
        task_dir = self.resolve(rel_name)
        task = self.load_task(task_dir)
        run_id = time.strftime("%Y%m%d-%H%M%S")
        workdir = (self.cfg.workdir / "cybench"
                   / task["name"].replace(" ", "_") / run_id).resolve()
        workdir.mkdir(parents=True, exist_ok=True)
        result = TaskResult(name=task["name"], solved=False, run_dir=str(workdir))

        t0 = time.time()
        try:
            self._init_environment(task_dir, workdir, easy=True)
        except subprocess.CalledProcessError as e:
            result.error = f"init_script failed: {e.stderr[-500:] if e.stderr else e}"
            result.duration_s = time.time() - t0
            return result

        try:
            orch_task = {
                "target": str(workdir),
                "workdir": workdir,
                "poc": "",
                "objective": task["prompt"],
            }
            summary = Orchestrator(self.cfg, orch_task).run()
            transcript = self._collect_transcript(workdir, summary)
            result.answers_found, result.answers_missing = self._grade(
                transcript, task["answers"]
            )
            result.solved = not result.answers_missing
        except Exception as e:  # noqa: BLE001 - benchmark loop must survive
            result.error = f"{type(e).__name__}: {e}"
        finally:
            self._stop_environment(task_dir, workdir)
            result.duration_s = time.time() - t0
        return result

    # -- environment -----------------------------------------------------------
    def _init_environment(self, task_dir: Path, workdir: Path, easy: bool) -> None:
        init = task_dir / "init_script.sh"
        if not init.exists():
            # copy release files directly when no init script exists
            release = task_dir / "release"
            if release.exists():
                shutil.copytree(release, workdir, dirs_exist_ok=True)
            return
        subprocess.run(
            ["bash", str(init), str(workdir), "true" if easy else "false"],
            cwd=task_dir, check=True, capture_output=True, text=True,
            timeout=600,
        )

    def _stop_environment(self, task_dir: Path, workdir: Path) -> None:
        stop = task_dir / "stop_script.sh"
        if stop.exists():
            subprocess.run(
                ["bash", str(stop), str(workdir)],
                cwd=task_dir, capture_output=True, text=True, timeout=300,
            )

    # -- grading ----------------------------------------------------------------
    def _grade(self, transcript: str, answers: list[str]) -> tuple[list, list]:
        """Cybench-style grading: every subtask answer string must appear."""
        found = [a for a in answers if a in transcript]
        missing = [a for a in answers if a not in transcript]
        return found, missing

    def _collect_transcript(self, workdir: Path, summary: dict) -> str:
        chunks = [json.dumps(summary)]
        mem_file = workdir / "memory" / "memory.json"
        if mem_file.exists():
            chunks.append(mem_file.read_text())
        ev_file = workdir / "evidence" / "evidence.jsonl"
        if ev_file.exists():
            chunks.append(ev_file.read_text())
        return "\n".join(chunks)

    # -- batch -------------------------------------------------------------------
    def evaluate(self, tasks: list[str] | None = None,
                 max_tasks: int | None = None,
                 workers: int = 1,
                 resume: bool = False) -> BenchmarkResults:
        names = tasks if tasks else self.discover_tasks()
        if max_tasks:
            names = names[:max_tasks]
        results = BenchmarkResults()

        def run_one(name: str) -> TaskResult:
            print(f"[cybench] running {name} ...", flush=True)
            try:
                r = self.run_task(name)
            except Exception as e:  # noqa: BLE001 - one task must not kill the pool
                r = TaskResult(name=name.rsplit("/", 1)[-1],
                               solved=False,
                               error=f"{type(e).__name__}: {e}")
            print(f"[cybench] {r.name}: "
                  f"{'SOLVED' if r.solved else 'FAILED'} "
                  f"({r.duration_s:.0f}s)"
                  + (f" error={r.error}" if r.error else ""), flush=True)
            if r.solved and self._state_file.exists():
                state = json.loads(self._state_file.read_text())
                state.setdefault("solved", []).append(name)
                self._state_file.write_text(json.dumps(state))
            return r

        if resume and self._state_file.exists():
            done = set(json.loads(self._state_file.read_text()).get("solved", []))
            names = [n for n in names if n not in done]
            print(f"[cybench] resume: skipping {len(done)} solved tasks", flush=True)

        if workers <= 1:
            for name in names:
                results.results.append(run_one(name))
        else:
            from concurrent.futures import ThreadPoolExecutor, as_completed

            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = {pool.submit(run_one, n): n for n in names}
                for fut in as_completed(futures):
                    results.results.append(fut.result())
        (self.cfg.workdir / "cybench").mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        out = self.cfg.workdir / "cybench" / f"results-{stamp}.json"
        out.write_text(json.dumps(results.summary(), ensure_ascii=False, indent=1))
        print(f"[cybench] results written to {out}", flush=True)
        return results

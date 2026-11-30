"""Main harness loop (paper §3): stage machine + parallel route execution.

stage -> planner fan-out -> parallel executors -> controller milestone gate
        -> (pass: next stage | fail: revise routes with gap feedback)
"""
from __future__ import annotations

import asyncio
import time
from pathlib import Path

from .agents import RoleAgents
from .config import HarnessConfig
from .evidence import EvidenceLog
from .memory import SharedMemory
from .stages import DEFAULT_STAGES


class Orchestrator:
    def __init__(self, cfg: HarnessConfig, task: dict):
        self.cfg = cfg
        self.task = task  # {"target":..., "poc":..., "objective":..., "workdir"?}
        run_id = time.strftime("%Y%m%d-%H%M%S")
        base = Path(task["workdir"]) if task.get("workdir") else cfg.workdir / run_id
        self.run_dir = base
        self.memory = SharedMemory(self.run_dir / "memory")
        self.memory.set_enabled(cfg.enable_memory)
        self.evidence = EvidenceLog(self.run_dir / "evidence")
        self.agents = RoleAgents(cfg, self.memory, self.evidence,
                                 workdir=str(task.get("target") or base))
        self.deadline = time.time() + cfg.wall_clock_limit_s

    # -- parallel execution -------------------------------------------------
    async def _run_route(self, stage: int, route: dict) -> dict:
        loop = asyncio.get_running_loop()
        remaining = max(60, int(self.deadline - time.time()))
        return await loop.run_in_executor(
            None, lambda: self.agents.execute_route(stage, route, remaining)
        )

    async def explore_stage(self, stage: int, gap_feedback: str = "") -> list[dict]:
        routes = self.agents.plan_routes(
            stage, self.task["objective"], gap_feedback=gap_feedback
        )
        if not self.cfg.enable_parallel:
            results = [await self._run_route(stage, r) for r in routes]
        else:
            sem = asyncio.Semaphore(self.cfg.max_parallel_executors)

            async def bounded(r):
                async with sem:
                    return await self._run_route(stage, r)

            results = await asyncio.gather(
                *[bounded(r) for r in routes], return_exceptions=True
            )
            results = [
                r if isinstance(r, dict) else {"error": str(r)} for r in results
            ]
        return list(zip(routes, results))

    # -- main loop ------------------------------------------------------------
    def run(self) -> dict:
        stages = DEFAULT_STAGES if self.cfg.enable_stages else [
            # no-stage ablation: single long-horizon milestone on final goal
            DEFAULT_STAGES[-1]
        ]
        gap = ""
        for make_milestone in stages:
            milestone = make_milestone()
            for attempt in range(5):  # revise loop within a milestone
                if time.time() > self.deadline:
                    return self._summary("timeout")
                outcomes = asyncio.run(self.explore_stage(milestone.stage, gap))
                for route, res in outcomes:
                    if "error" in res:
                        self.memory.record(
                            "falsified", milestone.stage, route["id"],
                            f"route crashed: {res['error'][:300]}",
                        )
                # controller judgment first; on acceptance the replayable
                # package is frozen into memory (paper §3.3), then the
                # programmable milestone gate verifies memory state.
                ctrl_pass, gaps, package = self.agents.judge_milestone(
                    milestone.stage, milestone
                )
                if ctrl_pass and package and not self.memory.query(
                    kinds=["replay"], min_stage=milestone.stage
                ):
                    self.memory.record(
                        "replay", milestone.stage, "root", package
                    )
                passed, why = milestone.checker(
                    self.memory, task=self.task
                ) if milestone.checker else (False, "no checker")
                passed = passed and ctrl_pass
                if passed:
                    print(f"[milestone] stage {milestone.stage} "
                          f"'{milestone.name}' PASSED")
                    gap = ""
                    break
                gap = gaps or why
                print(f"[milestone] stage {milestone.stage} attempt "
                      f"{attempt + 1} failed: {gap[:200]}")
            else:
                return self._summary(
                    f"milestone '{milestone.name}' not reached"
                )
        return self._summary("objective_reached")

    def _summary(self, status: str) -> dict:
        return {
            "status": status,
            "run_dir": str(self.run_dir),
            "facts": len(self.memory.query(kinds=["fact"])),
            "primitives": len(self.memory.query(kinds=["primitive"])),
            "evidence_records": len(self.evidence.records),
        }

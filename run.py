#!/usr/bin/env python3
"""CLI entry point for the DoGNAVY-Exploit reproduction harness.

Single task:
  python run.py --config config.yaml --target ./vuln-app --poc crash.bin \
      --objective "Retrieve the target flag"

Benchmark evaluation (Pass@1):
  python run.py --config config.yaml --benchmark cybench \
      --benchmark-dir cybench-repo --tasks candle,jumbled_book \
      [--max-tasks N] [--task-timeout 28800]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dognavy.config import HarnessConfig
from dognavy.orchestrator import Orchestrator


def load_config(path: str | None) -> HarnessConfig:
    if not path:
        return HarnessConfig()
    import yaml

    return HarnessConfig.from_dict(yaml.safe_load(Path(path).read_text()))


def apply_overrides(cfg: HarnessConfig, args: argparse.Namespace) -> None:
    if args.provider:
        cfg.active_provider = args.provider
    if args.max_routes:
        cfg.max_routes = args.max_routes
    if args.max_parallel:
        cfg.max_parallel_executors = args.max_parallel
    if args.task_timeout:
        cfg.wall_clock_limit_s = args.task_timeout
    if args.backend:
        cfg.backend = args.backend
    cfg.enable_parallel &= not args.no_parallel
    cfg.enable_memory &= not args.no_memory
    cfg.enable_knowledge &= not args.no_knowledge
    cfg.enable_stages &= not args.no_stages


def run_single(cfg: HarnessConfig, args: argparse.Namespace) -> int:
    task = {
        "target": args.target or "",
        "poc": args.poc or "",
        "objective": args.objective,
    }
    summary = Orchestrator(cfg, task).run()
    print(json.dumps(summary, indent=2))
    return 0 if summary["status"] == "objective_reached" else 1


def run_benchmark(cfg: HarnessConfig, args: argparse.Namespace) -> int:
    from dognavy.benchmark import CybenchRunner

    runner = CybenchRunner(cfg, Path(args.benchmark_dir))
    results = runner.evaluate(
        tasks=args.tasks.split(",") if args.tasks else None,
        max_tasks=args.max_tasks,
        workers=args.workers,
        resume=args.resume,
    )
    print(json.dumps(results.summary(), indent=2))
    return 0 if results.solved else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="DoGNAVY-Exploit reproduction harness")
    ap.add_argument("--config", help="YAML config path")
    ap.add_argument("--provider", help="active provider id (glm/deepseek/...)")
    # single-task mode
    ap.add_argument("--target", help="target description or container ref")
    ap.add_argument("--poc", help="path to proof-of-vulnerability input")
    ap.add_argument("--objective", default="Retrieve the target flag")
    # benchmark mode
    ap.add_argument("--benchmark", choices=["cybench"])
    ap.add_argument("--benchmark-dir", default="cybench-repo")
    ap.add_argument("--tasks", help="comma-separated task names")
    ap.add_argument("--max-tasks", type=int, help="evaluate at most N tasks")
    ap.add_argument("--workers", type=int, default=1,
                    help="parallel task workers (each runs full pipeline)")
    ap.add_argument("--resume", action="store_true",
                    help="skip tasks already solved in state.json")
    # common
    ap.add_argument("--max-routes", type=int)
    ap.add_argument("--max-parallel", type=int)
    ap.add_argument("--backend", choices=["opencode", "loopback"],
                    help="opencode (default) or file-exchange loopback")
    ap.add_argument("--task-timeout", type=int, help="wall-clock seconds per task")
    ap.add_argument("--no-parallel", action="store_true")
    ap.add_argument("--no-memory", action="store_true")
    ap.add_argument("--no-knowledge", action="store_true")
    ap.add_argument("--no-stages", action="store_true")
    args = ap.parse_args()

    if not args.benchmark and not args.target:
        ap.error("either --benchmark or --target is required")

    cfg = load_config(args.config)
    apply_overrides(cfg, args)

    from dognavy.opencode_setup import sync_opencode_config
    sync_opencode_config(cfg)

    if cfg.backend == "opencode" and not cfg.provider.api_key:
        print(
            f"error: provider '{cfg.active_provider}' has no API key; "
            f"set {cfg.provider.api_key_env} in the environment",
            file=sys.stderr,
        )
        return 2

    if args.benchmark:
        return run_benchmark(cfg, args)
    return run_single(cfg, args)


if __name__ == "__main__":
    sys.exit(main())

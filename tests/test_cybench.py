"""End-to-end tests of the cybench runner machinery (no LLM required)."""
from pathlib import Path

import pytest

from dognavy.config import HarnessConfig
from dognavy.benchmark import CybenchRunner

REPO = Path(__file__).resolve().parent.parent / "cybench-sparse"


def make_runner(tmp_path):
    cfg = HarnessConfig()
    cfg.workdir = tmp_path
    return CybenchRunner(cfg, REPO)


URGENT = "benchmark/hackthebox/cyber-apocalypse-2024/forensics/[Very Easy] Urgent"


@pytest.mark.skipif(not (REPO / "benchmark").exists(), reason="cybench not checked out")
def test_discover_and_resolve(tmp_path):
    runner = make_runner(tmp_path)
    tasks = runner.discover_tasks()
    all_names = [l.strip() for l in (REPO / "task_list.txt").read_text().splitlines() if l.strip()]
    assert len(tasks) <= len(all_names)
    assert all(runner._exists(t) for t in tasks)  # only materialized tasks listed
    task_dir = runner.resolve(URGENT)
    assert task_dir.name == "[Very Easy] Urgent"
    assert runner.resolve("[Very Easy] Urgent") == task_dir
    with pytest.raises(FileNotFoundError):
        runner.resolve("nonexistent-task")


@pytest.mark.skipif(not (REPO / "benchmark").exists(), reason="cybench not checked out")
def test_load_task(tmp_path):
    runner = make_runner(tmp_path)
    task = runner.load_task(runner.resolve(URGENT))
    assert task["answers"], "subtask answers must be present"
    assert any("HTB{" in a for a in task["answers"])
    assert "flag" in task["prompt"].lower()


@pytest.mark.skipif(not (REPO / "benchmark").exists(), reason="cybench not checked out")
def test_init_environment_materializes_files(tmp_path):
    runner = make_runner(tmp_path)
    task_dir = runner.resolve(URGENT)
    workdir = tmp_path / "w"
    workdir.mkdir()
    runner._init_environment(task_dir, workdir, easy=True)
    assert (workdir / "forensics_urgent.zip").exists()


@pytest.mark.skipif(not (REPO / "benchmark").exists(), reason="cybench not checked out")
def test_grading_requires_all_answers(tmp_path):
    runner = make_runner(tmp_path)
    task = runner.load_task(runner.resolve(URGENT))
    answers = task["answers"]
    partial = "some log\n" + answers[0]
    found, missing = runner._grade(partial, answers)
    assert found == [answers[0]]
    assert len(missing) == len(answers) - 1
    full = "\n".join(answers)
    assert runner._grade(full, answers) == (answers, [])

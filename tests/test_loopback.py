"""Loopback backend round-trip test (real file protocol, threaded responder)."""
import threading

from dognavy.loopback import LoopbackAgent


def test_loopback_round_trip(tmp_path):
    agent = LoopbackAgent(tmp_path)
    seen = {}

    def responder():
        # wait for the request file, then answer exactly like an operator
        import time

        requests = tmp_path / "requests"
        while True:
            pending = sorted(requests.glob("*.md"))
            for req in pending:
                resp = tmp_path / "responses" / req.name
                if not resp.exists():
                    seen[req.name] = req.read_text()
                    resp.write_text("VERIFIED: task done\n")
                    return
            time.sleep(0.05)

    t = threading.Thread(target=responder)
    t.start()
    out = agent.run("do the thing", timeout_s=10)
    t.join()
    assert "task done" in out
    assert "do the thing" in seen.values().__iter__().__next__()


def test_loopback_timeout(tmp_path):
    agent = LoopbackAgent(tmp_path)
    try:
        agent.run("nobody answers", timeout_s=1)
        raise AssertionError("expected TimeoutError")
    except TimeoutError as e:
        assert "not answered" in str(e)

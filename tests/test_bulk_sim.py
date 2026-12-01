import dataclasses
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import bulk_sim  # noqa: E402
import run_extension  # noqa: E402


def test_bulk1_matches_released_simulator():
    kw = dict(seed=7, start_hour=0, generate_addition_probabilities=True, removal_probability=0.25)
    released = dataclasses.asdict(bulk_sim.Simulator(**kw).simulate())
    ours = dataclasses.asdict(bulk_sim.BulkSimulator(bulk_size=1, **kw).simulate())
    assert released == ours


def test_bulk4_creates_bulk_events_and_keeps_rate_close():
    a = [bulk_sim.run_one((0.25, s, 1)) for s in range(900_201, 900_221)]
    b = [bulk_sim.run_one((0.25, s, 4)) for s in range(900_201, 900_221)]
    assert sum(r["bulk_events"] for r in b) > 0
    assert sum(r["bulk_events"] for r in a) == 0
    pa = sum(r["preemptions"] for r in a) / len(a)
    pb = sum(r["preemptions"] for r in b) / len(b)
    assert abs(pb - pa) / pa < 0.25


def test_analyse_verdicts():
    def rows(d):
        out = []
        for s in run_extension.SEEDS:
            out.append({"bulk_size": 1, "seed": s, "fatal_failures": 0, "preemptions": 100, "fatal_at_bulk": 0, "value": 3.0})
            out.append({"bulk_size": 4, "seed": s, "fatal_failures": d(s), "preemptions": 100, "fatal_at_bulk": d(s), "value": 2.9})
        return out
    assert run_extension.analyse(rows(lambda s: s % 2))["verdict"] == "supported"
    assert run_extension.analyse(rows(lambda s: 0))["verdict"] == "inconclusive"
    assert run_extension.analyse(rows(lambda s: (s % 4 == 0) - (s % 4 == 1)))["verdict"] == "tie"


def test_runner_refuses_on_broken_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    out = tmp_path / "ext"
    try:
        run_extension.main(str(out))
    except SystemExit as exc:
        assert "seal check failed" in str(exc)
    else:
        raise AssertionError("runner started with a broken seal")
    assert not out.exists()


def test_runner_refuses_to_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: [])
    out = tmp_path / "ext"
    out.mkdir()
    try:
        run_extension.main(str(out))
    except SystemExit as exc:
        assert "refusing to overwrite" in str(exc)
    else:
        raise AssertionError("runner overwrote an existing result directory")
    assert list(out.iterdir()) == []

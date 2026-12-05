import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import limeqo_replay as lq  # noqa: E402
import analyze  # noqa: E402


def toy():
    rng = np.random.RandomState(0)
    m = np.round(np.exp(rng.rand(12, 4) @ rng.rand(4, 6)), 3)
    m[:, 3] = m[:, 2]
    init = np.zeros_like(m)
    init[:, 0] = 1
    return m, init


def test_unique_mask_counts_equal_latency_once():
    m, _ = toy()
    u = lq.unique_mask(m)
    assert (u[:, 2] + u[:, 3] == 1).all()


def test_rank_rows_policies_differ():
    cur = np.array([10.0, 1.0])
    pred = np.array([8.0, 0.2])
    assert list(lq.rank_rows("ratio", cur, pred)) == [1, 0]
    assert list(lq.rank_rows("absolute", cur, pred)) == [0, 1]
    with pytest.raises(ValueError):
        lq.rank_rows("other", cur, pred)


@pytest.mark.parametrize("policy", lq.POLICIES)
def test_run_never_regresses_and_is_seeded(policy):
    m, init = toy()
    a = lq.run(m, init, policy, seed=3, budget_s=m[:, 0].sum())
    b = lq.run(m, init, policy, seed=3, budget_s=m[:, 0].sum())
    assert a == b
    lat = [s["total_latency_s"] for s in a]
    assert lat[0] == pytest.approx(m[:, 0].sum())
    assert all(x >= y - 1e-9 for x, y in zip(lat, lat[1:]))
    assert lat[-1] >= m.min(axis=1).sum() - 1e-9


def test_latency_at_takes_last_step_within_budget():
    steps = [{"explore_s": 0, "total_latency_s": 9}, {"explore_s": 5, "total_latency_s": 7},
             {"explore_s": 11, "total_latency_s": 4}]
    assert lq.latency_at(steps, 10) == 7


def test_verdict_bands():
    assert analyze.verdict({"lo_s": -300, "hi_s": -200}) == "absolute better"
    assert analyze.verdict({"lo_s": 200, "hi_s": 300}) == "ratio better"
    assert analyze.verdict({"lo_s": -50, "hi_s": 50}) == "tie"
    assert analyze.verdict({"lo_s": -200, "hi_s": 50}) == "inconclusive"


def test_runner_refuses_without_valid_seal(tmp_path):
    runner = os.path.join(PKG, "scripts", "run_extension.py")
    src = open(runner).read()
    assert "check_seal" in src and "never overwritten" in src
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        r = subprocess.run([sys.executable, runner], capture_output=True, text=True)
        assert r.returncode != 0

# Adapted from LimeQO (https://github.com/zixy17/LimeQO @ d560b2fe7448f246d4cc7a7f8c5b20bebafc06b0),
# limeqo.ipynb cells 2 to 7. MIT License, Copyright (c) 2026 Zixuan Yi. See THIRD_PARTY_NOTICES.md.
# Changes: a local RandomState instead of the global seed, a "policy" switch for the row ranking,
# a stop when no unexplored cell is left, and per-step mechanism counters.
import numpy as np
import pandas as pd

POLICIES = ("ratio", "absolute")


def load(workload, data_dir):
    matrix = pd.read_csv(f"{data_dir}/{workload}-matrix.csv", index_col="filename").to_numpy()
    init_mask = np.load(f"{data_dir}/init_{workload}_mask.npy")
    return matrix, init_mask


def censored_als(X, mask, cutoffs, rng, rank=5, niters=50, lambda_=0.2):
    n, m = X.shape
    A = rng.rand(n, rank)
    B = rng.rand(m, rank)
    for _ in range(niters):
        target = X + (1 - mask) * (A @ B.T)
        violations = (target < cutoffs) & (cutoffs > 0)
        target[violations] = cutoffs[violations]
        A = np.linalg.solve(B.T @ B + lambda_ * np.eye(rank), (target @ B).T).T
        A[A < 0] = 0
        target = X + (1 - mask) * (A @ B.T)
        violations = (target < cutoffs) & (cutoffs > 0)
        target[violations] = cutoffs[violations]
        B = np.linalg.solve(A.T @ A + lambda_ * np.eye(rank), (target.T @ A).T).T
        B[B < 0] = 0
    return X + (1 - mask) * (A @ B.T)


def unique_mask(matrix):
    """1 for the first column of each group of equal latencies in a row; equal latency means same plan."""
    u = np.zeros(matrix.shape)
    for i in range(matrix.shape[0]):
        _, first = np.unique(matrix[i], return_index=True)
        u[i, first] = 1
    return u


def same_hints(matrix, i, j):
    return np.where(matrix[i] == matrix[i, j])[0]


def min_observed(matrix, mask):
    R = matrix * mask
    R[R == 0] = np.inf
    return R.min(axis=1)


def rank_rows(policy, current, predicted_min):
    if policy == "ratio":
        score = (current - predicted_min) / predicted_min
    elif policy == "absolute":
        score = current - predicted_min
    else:
        raise ValueError(policy)
    return np.argsort(-score, kind="stable")


def run(matrix, init_mask, policy, seed, budget_s, m=8, alpha=1.0, beta=15.0):
    """Replay LimeQO until exploration time exceeds budget_s. Exploration time = observed unique cells
    plus timeouts minus the default column, the limeqo.ipynb convention."""
    rng = np.random.RandomState(seed)
    default_time = matrix[:, 0].sum()
    opt_time = matrix.min(axis=1).sum()
    umask = unique_mask(matrix)
    mask = init_mask.astype(float).copy()
    explored = mask.copy()
    timeout_m = np.zeros_like(matrix, dtype=float)
    timeout = 0.0
    steps = []
    while True:
        explore_s = (matrix * mask * umask).sum() + timeout - default_time
        cur = min_observed(matrix, mask)
        step = {"explore_s": float(explore_s), "total_latency_s": float(cur.sum())}
        if explore_s > budget_s or cur.sum() <= opt_time + 1e-9:
            steps.append(step)
            break
        log_pred = censored_als(np.log1p(matrix * mask), mask, np.log1p(timeout_m), rng)
        nonfinite = int((~np.isfinite(log_pred)).sum())
        with np.errstate(over="ignore"):
            pred = np.expm1(log_pred)
        pred = pred * (1 - mask)
        pred[pred == 0] = np.inf
        pick = np.argmin(pred, axis=1)
        pred_min = pred.min(axis=1)
        cnt = model_picks = model_timeouts = 0
        picked_latency = []
        for r in rank_rows(policy, cur, pred_min):
            if cnt >= m:
                break
            h = pick[r]
            tol = min(alpha * cur[r], beta * pred[r, h])
            if np.isinf(pred[r, h]) or explored[r, h] != 0 or pred[r, h] >= tol:
                continue
            same = same_hints(matrix, r, h)
            model_picks += 1
            picked_latency.append(float(cur[r]))
            if matrix[r, h] >= cur[r]:
                explored[r, same] = 1
            if matrix[r, h] >= tol:
                timeout_m[r, same] = tol
                timeout += tol
                model_timeouts += 1
                continue
            mask[r, same] = 1
            explored[r, same] = 1
            cnt += 1
        random_fill = 0
        while cnt < m and (explored == 0).any():
            cur = min_observed(matrix, mask)
            i = rng.randint(mask.shape[0])
            j = rng.randint(mask.shape[1])
            if mask[i, j] == 0 and explored[i, j] == 0:
                same = same_hints(matrix, i, j)
                if matrix[i, j] >= cur[i]:
                    timeout += cur[i]
                    explored[i, same] = 1
                    timeout_m[i, same] = cur[i]
                    continue
                explored[i, same] = 1
                mask[i, same] = 1
                cnt += 1
                random_fill += 1
        step.update(model_picks=model_picks, model_timeouts=model_timeouts, random_fill=random_fill, nonfinite_pred=nonfinite,
                    picked_mean_latency_s=float(np.mean(picked_latency)) if picked_latency else None)
        steps.append(step)
    return steps


def latency_at(steps, budget_s, key_x="explore_s", key_y="total_latency_s"):
    """Total latency of the last recorded step whose exploration time is at most budget_s."""
    best = None
    for s in steps:
        if s[key_x] <= budget_s:
            best = s[key_y]
    return best

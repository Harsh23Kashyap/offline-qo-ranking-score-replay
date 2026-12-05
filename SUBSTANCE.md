# Substance

## What an expert learns

On replayed CEB latencies, swapping LimeQO's ratio ranking score (Eq. 6) for predicted absolute saving makes total latency worse by 256.8 s at the 0.5x budget (95% interval [212.2, 301.3] s, 26 vs 26 seeds), which supports a design choice the paper did not test.

## Strongest objection

Only one alternative score was tried, and only on replayed latencies from one machine. The absolute score may lose because ALS overestimates savings on long queries, not because ratios are better in principle; a score that keeps the ratio but floors short queries, or a run on fresh latencies, could change the picture.

## Auditor verdict

Accept. The primary endpoint (CEB 0.5x, 26 vs 26 seeds, +256.8 s, 95% interval [212.2, 301.3] s) was recomputed by an independent validator to 1e-6 and reproduced bit for bit by a clean rerun (104 of 104 runs). The finding is narrow, one alternative score on replayed latencies from one machine, and the page and README say so. It is a negative result on a design choice the paper did not test, which is a real, checkable contribution rather than a thin one.

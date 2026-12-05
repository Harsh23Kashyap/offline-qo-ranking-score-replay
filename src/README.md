# src/

`limeqo_replay.py` is the LimeQO replay: loading a released latency matrix, the ALS completion, row ranking by the `ratio` (paper, Eq. 6) or `absolute` policy, and the exploration loop with per-step counters. It adapts MIT code from LimeQO at commit d560b2fe (notebook cells 2 to 7); the changes are listed in its header and the license is in `THIRD_PARTY_NOTICES.md`.

# Data and licenses

| Item | Source | Version | License | In this package |
|---|---|---|---|---|
| Paper: Low Rank Learning for Offline Query Optimization (Yi, Tian, Ives, Marcus), SIGMOD 2025 | https://arxiv.org/abs/2504.06399 | arXiv 2504.06399v1 | ACM copyright; author-posted preprint | Cited only; the PDF is not included |
| Latency matrices and initial masks (`dataset/ceb-matrix.csv`, `dataset/init_ceb_mask.npy`, `dataset/job-matrix.csv`, `dataset/init_job_mask.npy`) | https://github.com/zixy17/LimeQO | commit d560b2fe7448f246d4cc7a7f8c5b20bebafc06b0 | MIT | Not copied; fetched by the user (see `README.md`); sha256 values in `FEASIBILITY.md` |
| Authors' released CEB runs (`experiment/ceb/{limeqo,greedy,random}/*.json`) | same repository | same commit | MIT | Not copied; read by the baseline only |
| Replay code adapted from `limeqo.ipynb` | same repository | same commit | MIT | `src/limeqo_replay.py`, notice in `THIRD_PARTY_NOTICES.md` |
| Run outputs in `results/` | produced by this project | see `results/extension-run.json` | MIT, as our code | Yes |
| Python packages (numpy 2.2.6, pandas 2.2.3, pytest 8.3.5) | PyPI | pinned in `environment/uv.lock` | BSD-3-Clause (numpy, pandas), MIT (pytest) | Installed by `uv sync`, not bundled |
| Vite, TypeScript | npm | pinned in `website/package-lock.json` | MIT, Apache-2.0 | Dev dependencies, not bundled beyond Vite's build of our code |

Our own code and text are under the MIT license in `LICENSE`.

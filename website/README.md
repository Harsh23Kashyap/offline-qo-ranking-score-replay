# website/

Static site built with Vite and TypeScript.

- `build/project_data.py` projects the 104 validated run files in `../results/extension/` into `public/data.json`, checking hashes.
- `build/check_projection.py` (`npm run check`) checks the projection, links and claims against `../claims.json`.
- `tools/check_export.py <export.json>` recomputes a seed-bench export from `../results/extension/`.
- `npm ci`, then `npm run build` writes `dist/`. `SITE_BASE` sets the base path (default `./`). `npm run preview` binds 127.0.0.1.

Design notes are in `UI-SPEC.md` and `UNSLOP_REVIEW.md`.

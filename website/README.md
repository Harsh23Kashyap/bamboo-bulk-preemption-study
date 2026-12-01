# website

Static site for this study (Vite and TypeScript). `build/project_data.py` writes `dist/data.json` from `claims.json`, the analysis and the 800 sealed rows after checking both validations passed; `build/check_projection.py` checks it. `tools/check_export.py <case file>` ties an exported case back to the data and the rows.

- Install: `npm ci`
- Build: `npm run build` (writes `dist/`)
- Check: `npm run check`
- Preview: `npm run preview`
- Base path: set `SITE_BASE` (default `./`) and rebuild.

Design notes: `UI-SPEC.md`, `UNSLOP_REVIEW.md`.

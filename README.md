# Crochet Templates

A small project that turns photos into crochet & cross-stitch charts.
Live at **<https://crochet.livneh.xyz/>** — installable as a PWA.

Built (with my daughter Noa in mind) so she can take her own pictures and
turn them into chunky-stitch wall art without me having to fiddle with
spreadsheets every time.

## What's in this repo

| Path | What it is |
|---|---|
| [`webapp/`](./webapp) | The browser app — React + TypeScript + Vite, pure client-side, deployable to Azure Static Web Apps. This is the live site. |
| [`make_templates.py`](./make_templates.py) | The original offline CLI that does the same thing in Python + Pillow. Useful for batch processing or as reference for the algorithm. |
| `.github/workflows/` | CI: every push to `main` builds `webapp/` and deploys to Azure SWA. |

Source pictures and generated outputs are not committed (they're personal).

## Features

- **Two project modes**: Crochet (10–40 cell grid) and Cross-stitch (50–300)
- **Per-image settings**: grid size, max colors, color-merge threshold, symbol overlays
- **Auto palette merging** — collapses near-identical colors so a near-monochrome
  image doesn't become 6 indistinguishable yarns
- **Symbol overlays** (●▲■◆…) so similar colors stay readable on print
- **Click-to-mark** progress while you stitch, with progress saved per device
- **Zoom** (Fit / 50% / 100% / 200% / 400%) with scroll & pinch
- **Persistence** — pictures, settings, and progress survive a refresh
  (IndexedDB, no backend)
- **PWA** — installable on iPhone Safari, Chrome Android, and desktop browsers;
  works offline

## Local development

```bash
cd webapp
npm install
npm run dev
```

Then open <http://localhost:5173>.

## Production build

```bash
cd webapp
npm run build      # outputs webapp/dist
npm run preview    # serve the built bundle locally
```

## Deploying to Azure Static Web Apps

The included GitHub Actions workflow takes care of CI/CD: every push to `main`
builds and deploys to the existing Static Web App, provided the repo secret
`AZURE_STATIC_WEB_APPS_API_TOKEN` is set.

## License

MIT

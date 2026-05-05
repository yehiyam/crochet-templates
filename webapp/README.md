# Crochet Pixel-Art Templates — Webapp

A small browser app that turns a photo into a crochet chart: a 25×25-ish grid
of solid colors, with numbered rows and columns, a yarn legend with cell
counts, and a tap-to-mark progress mode for use while you're crocheting.

Everything runs in the browser — no upload, no backend, no data leaves the
device.

## Local development

Requires Node 20+.

```bash
cd webapp
npm install
npm run dev
```

Then open the URL Vite prints (default <http://localhost:5173>).

## Build

```bash
npm run build       # outputs to webapp/dist
npm run preview     # serve the built app locally
```

## Features

- Drag-and-drop multi-upload (JPG/PNG; iPhone EXIF orientation is respected)
- Per-image grid size (10–40), max colors (2–10), and merge-similar-colors slider
- Symbol overlays per color (●▲■◆…) so similar colors are easy to tell apart
- Color legend with **cell counts** (so you can buy enough yarn)
- "Highlight only this color" view
- **Mark while crocheting** mode — tap any cell to check it off; saved per device
- Download as PNG (the saved chart includes any progress check marks)
- Defaults panel — settings applied to newly added images

## Deploying to Azure Static Web Apps

1. Push this repo to GitHub (the workflow at
   `.github/workflows/azure-static-web-apps.yml` assumes the webapp is in the
   `webapp/` subdirectory; adjust `app_location` if you put it at the repo root).
2. In the Azure Portal, **Create resource → Static Web App**:
   - **Plan**: Free
   - **Source**: GitHub → select your repo and the `main` branch
   - **Build presets**: Custom
   - **App location**: `/webapp`
   - **Api location**: *(leave blank)*
   - **Output location**: `dist`
3. Azure adds the deployment token as a GitHub secret named
   `AZURE_STATIC_WEB_APPS_API_TOKEN` and creates the workflow file (the one in
   this repo is compatible — Azure may overwrite it during the wizard).
4. Push to `main` → app is built and deployed; Azure prints a public URL.

### Manual deploy alternative (no GitHub)

```bash
npm install -g @azure/static-web-apps-cli
npm run build
swa deploy ./dist --env production
```

## How the templates are produced

1. Decode the file with `createImageBitmap(file, { imageOrientation: 'from-image' })`.
2. Square-pad onto a white canvas (so non-square photos don't get stretched).
3. Downsample to `GRID × GRID` using browser high-quality smoothing.
4. **Median-cut quantize** to up to `paletteSize` colors.
5. **Greedy palette merge by usage** — colors within `mergeDistance` (RGB
   euclidean) of a more-used color are folded into it. This collapses
   monochromatic photos (e.g., a mostly-green ghast) to a useful number of
   distinguishable yarns rather than 6 nearly-identical greens.
6. Render the final canvas: cell rectangles, gridlines (thicker every 5 cells),
   1..N axis numbers, and a legend with swatches, symbols, hex codes, and cell
   counts.

The companion Python script `../make_templates.py` does the same thing offline
for batch use.

## Project layout

```
webapp/
  src/
    main.tsx, App.tsx, index.css, vite-env.d.ts
    hooks/useImages.ts          # state, localStorage progress, concurrency-limited processing
    lib/
      types.ts                  # TemplateSettings, TemplateResult
      symbols.ts                # glyph set + luminance contrast helper
      quantize.ts               # median-cut + greedy palette merge
      imageProcessing.ts        # decode/pad/downsample + render to canvas
      utils.ts                  # SHA-256 hash, download helper
    components/
      Uploader.tsx              # drag-and-drop + file picker
      SettingsPanel.tsx         # sliders + checkbox
      TemplateCard.tsx          # one card per uploaded image
      InteractiveGrid.tsx       # tap-to-mark canvas
  staticwebapp.config.json      # Azure SWA SPA fallback
  .github/workflows/            # CI/CD for Azure SWA
```

# MetaGO — End-to-End Analytics Dashboard (April 2026)

A single-file HTML analytics dashboard combining Microsoft Clarity (behavioural), Mixpanel (funnel), and CRM (payer & member profiles) for MetaGO's landing pages.

## Deploy

This is a static site. Push to a Vercel-linked git remote and it ships as-is — Vercel auto-detects `index.html`.

```bash
git push origin main
```

No build step, no dependencies. The dashboard is a single ~5.7 MB HTML file with all CSS, JavaScript, base64 screenshots, and Chart.js init inline (Chart.js itself is loaded from cdnjs).

## Updating the data

The HTML is generated from a Python build pipeline that lives outside this folder. To rebuild after a data drop:

1. Re-run `gen.py` in the build folder
2. Copy the fresh `metago-dashboard-april.html` over `deploy/index.html`
3. Commit and push

## Structure

- `index.html` — the dashboard (single self-contained file)
- `vercel.json` — caching and security headers
- `.gitignore` — standard exclusions

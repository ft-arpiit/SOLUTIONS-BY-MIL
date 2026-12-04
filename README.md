# SOLUTIONS BY MIL website
Static site, no framework and no build step needed to host it. Serve the folder with any static host.

- Edit content in `tools/build.py`, then run `python3 tools/build.py` to regenerate all 8 HTML pages. The build also lints for double-escaped text, leftover review markers, stray prices and broken internal links or anchors.
- Styles: `assets/css/style.css`. Behaviour (menu, reveal, FAQ search, email-app form): `assets/js/site.js`.
- To publish a MIL-authored report: add the PDF to `assets/reports/`, then add a card for it in the "From MIL" section of `research()` in `tools/build.py`.
- `original/` holds the untouched original page, the previous audit and the previous version's source (v2) for reference.
See `IMPLEMENTATION_REPORT.md`.

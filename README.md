# A registry for your agents

The publishing site for the agentic framework: a long-form, README-style page in Turkish and
English, plus the 14-slide deck it grew out of.

**Site:** https://ilkerhalil.github.io/agentic-framework-talk/ ·
[English](https://ilkerhalil.github.io/agentic-framework-talk/en.html)

The page tells the whole system through one run — a single claim (`CLM-42`) going from an
unregistered idea to a signed Merkle root — and then explains each layer: three contracts, eight
gates, the single run-time gate, MCP schema approval, evidence, region failover, the eval loop,
the package split, and the honest limits.

## What is in the repo

- `index.html` — Turkish page (13 sections, sticky table of contents, dark mode)
- `en.html` — English page, same sections and anchors
- `assets/site.css`, `assets/site.js` — no framework, no build step: theme toggle, TOC
  highlighting, copy buttons
- `deck/assets/{planes,gate}-{tr,en}.png` — the two diagrams, one pair per language
- `out/agentic-governance-{tr,en}.pdf|pptx` — the 14-slide deck, linked from the page
- `deck/build.py`, `deck/diagrams.py` — the slide sources (python-pptx + PIL)

Every number on the page comes from the repos: `agent-registry` 356 tests (+6 skipped),
`agent-registry-sdk` 10, `agent-runner` 44 (94% coverage), `evalkit` 34 (93% coverage) — 444 in
total, four green CI pipelines. Every terminal block is a real run, not an illustration.

## Local preview

```bash
python3 -m http.server 8765        # then open http://127.0.0.1:8765/
```

Open the page over HTTP, not `file://`: browsers cache `file://` stylesheets aggressively, so CSS
edits appear not to apply.

## Rebuilding the deck

```bash
uv venv /tmp/deckenv
uv pip install --python /tmp/deckenv/bin/python python-pptx pillow
/tmp/deckenv/bin/python deck/diagrams.py     # deck/assets/{planes,gate}-{tr,en}.png
/tmp/deckenv/bin/python deck/build.py tr en  # out/agentic-governance-{tr,en}.pptx
soffice --headless --convert-to pdf --outdir out out/agentic-governance-tr.pptx
soffice --headless --convert-to pdf --outdir out out/agentic-governance-en.pptx
```

Slide layout note: long titles shrink automatically (31pt up to 46 characters, 26pt above), and
slides whose bullets wrap carry their own `s*_size` / `s*_gap` values in `TEXT` — English text is
longer than Turkish and collides at the Turkish spacing.

## License

MIT · İlker Halil Türer

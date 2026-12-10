# A registry for your agents

The publishing site for **docket** (the registry for agents): a long-form, README-style page in Turkish and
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
- `assets/api-shapes.json` — response shapes extracted from the registry code (see below)
- `deck/assets/{planes,gate}-{tr,en}.png` — the two diagrams, one pair per language
- `out/agentic-governance-{tr,en}.pdf|pptx` — the 14-slide deck, linked from the page
- `deck/build.py`, `deck/diagrams.py` — the slide sources (python-pptx + PIL)

Every number on the page comes from the repos, measured with the same commands the page shows:
`docket-server` 382 tests (+6 skipped, 93% coverage), `docket-sdk` 16, `docket-runner` 47 (94%),
`docket-evalkit` 34 (92%) — 479 in total, four green CI pipelines. The GitHub repositories keep
their old names; the distributions are `docket-*`. Every terminal block is a real run, not an illustration.

## Documented responses are checked against the code

A page that shows a JSON body is making a testable claim. Two scripts keep that claim honest, and
CI runs both on every push:

```bash
# 1. read the response shapes out of the registry source (AST, nothing executed)
scripts/gen_shapes.py --registry ../agentic-framework --out assets/api-shapes.json

# 2. compare every <pre data-shape="..."> block with those shapes
scripts/check_docs.py
```

`check_docs.py` fails when a page invents a field — it is what caught `to_size`/`path` in an
earlier draft of the consistency example. The CI job also fails if `assets/api-shapes.json` is
stale relative to `agent-registry` main, so a renamed field cannot sit quietly in the site.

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

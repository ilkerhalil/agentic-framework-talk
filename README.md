# A registry for your agents — deck

14 slides, Turkish and English: what the registry, the SDK, the runner and evalkit actually do —
and what they do not do.

**Deck:** https://ilkerhalil.github.io/agentic-framework-talk/ (TR / EN switch in the page)

- `out/agentic-governance-tr.pdf` / `-en.pdf` — PDF, 14 slides, 16:9
- `out/agentic-governance-tr.pptx` / `-en.pptx` — editable PowerPoint
- `deck/build.py` — slide generator, both languages (python-pptx, DejaVu Sans)
- `deck/diagrams.py` — two diagrams per language (PIL; DejaVu Sans keeps Turkish glyphs correct)

## Rebuild

```bash
uv venv /tmp/deckenv
uv pip install --python /tmp/deckenv/bin/python python-pptx pillow
/tmp/deckenv/bin/python deck/diagrams.py     # assets/{planes,gate}-{tr,en}.png
/tmp/deckenv/bin/python deck/build.py tr en  # out/agentic-governance-{tr,en}.pptx
soffice --headless --convert-to pdf --outdir out out/agentic-governance-tr.pptx
soffice --headless --convert-to pdf --outdir out out/agentic-governance-en.pptx
```

## Numbers

Measured from the repos: `agent-registry` 356 (+6 skipped), `agent-registry-sdk` 10,
`agent-runner` 44 (94% coverage), `evalkit` 34 (93% coverage) — 444 tests, four green CI pipelines.

## Slides

1. Cover · 2. The problem · 3. Two planes, four parts · 4. Three contracts · 5. Eight gates
· 6. One gate at run time · 7. Approve the MCP schema, not the name · 8. Evidence
· 9. Region failover and drain · 10. Learning from production · 11. The client contract as a package
· 12. Where we stand · 13. Honest limits · 14. Closing

## Layout note

Long titles shrink automatically (31pt up to 46 characters, 26pt above). Slides with
two-line bullets carry their own `s*_size` / `s*_gap` values in `TEXT` — English text is longer
than Turkish and will collide at the Turkish spacing.

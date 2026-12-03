# Ajanlar için bir kayıt defteri — sunum

14 slaytlık Türkçe sunum: kayıt defteri, SDK, runner ve evalkit'in ne yaptığı ve neyi yapmadığı.

- **Sunum:** https://ilkerhalil.github.io/agentic-framework-talk/
-  — PDF (14 slayt)
-  — düzenlenebilir PowerPoint
-  — slayt üretici (python-pptx)
-  — iki diyagram (PIL, DejaVu Sans)

Yeniden üretmek için:

```bash
uv venv /tmp/deckenv && uv pip install --python /tmp/deckenv/bin/python python-pptx pillow
/tmp/deckenv/bin/python deck/diagrams.py
/tmp/deckenv/bin/python deck/deck.py
soffice --headless --convert-to pdf --outdir out out/agentic-governance-tr.pptx
```

Rakamlar repolardan ölçülmüştür: 356 + 10 + 44 + 34 = 444 test; runner %94, evalkit %93 kapsam.

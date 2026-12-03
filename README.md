# Ajanlar için bir kayıt defteri — sunum

14 slaytlık Türkçe sunum: kayıt defteri, SDK, runner ve evalkit'in ne yaptığı — ve neyi yapmadığı.

**Sunum:** https://ilkerhalil.github.io/agentic-framework-talk/

- `out/agentic-governance-tr.pdf` — PDF (14 slayt, 16:9)
- `out/agentic-governance-tr.pptx` — düzenlenebilir PowerPoint
- `deck/deck.py` — slayt üretici (python-pptx, DejaVu Sans)
- `deck/diagrams.py` — iki diyagram (PIL; Türkçe karakter için DejaVu Sans)

## Yeniden üretmek

```bash
uv venv /tmp/deckenv
uv pip install --python /tmp/deckenv/bin/python python-pptx pillow
/tmp/deckenv/bin/python deck/diagrams.py
/tmp/deckenv/bin/python deck/deck.py
soffice --headless --convert-to pdf --outdir out out/agentic-governance-tr.pptx
```

## Rakamlar

Repolardan ölçüldü: `agent-registry` 356 (+6 atlanan), `agent-registry-sdk` 10,
`agent-runner` 44 (%94 kapsam), `evalkit` 34 (%93 kapsam) — toplam 444 test, dört CI hattı yeşil.

## İçerik

1. Kapak · 2. Problem · 3. İki düzlem, dört parça · 4. Üç sözleşme · 5. Sekiz kapı
· 6. Çalışma zamanında tek kapı · 7. MCP'de adı değil şemayı onayla · 8. Kanıt
· 9. Bölge failover ve drain · 10. Üretimden öğrenme · 11. İstemci sözleşmesi ayrı paket
· 12. Bugünkü tablo · 13. Dürüst sınırlar · 14. Kapanış

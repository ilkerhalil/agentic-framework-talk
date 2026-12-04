#!/usr/bin/env python3
"""Sayfadaki JSON örneklerini `assets/api-shapes.json` ile karşılaştırır.

Kural: `<pre data-shape="...">` içindeki her JSON nesnesinin anahtarları, kod
tarafından üretilen şekillerin anahtarlarının alt kümesi olmalı. Sayfada koddan
uymayan tek bir alan adı varsa kontrol düşer — bu, `to_size`/`path` gibi
uydurma gövdenin yayına gitmesini engelleyen şeydir.

Kullanım:
    scripts/check_docs.py                     # index.html + en.html
    scripts/gen_shapes.py --registry ../agentic-framework --out assets/api-shapes.json
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHAPES = ROOT / "assets" / "api-shapes.json"
PAGES = ["index.html", "en.html"]
BLOCK = re.compile(r'<pre\s+data-shape="([^"]+)"[^>]*>(.*?)</pre>', re.DOTALL)


def json_objects(text: str) -> list[dict]:
    """Bloktaki `{` ile başlayan satır gruplarını JSON olarak okur."""
    objects: list[dict] = []
    buffer: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not buffer and not stripped.startswith("{"):
            continue
        buffer.append(line)
        if stripped.endswith("}") and buffer:
            candidate = "\n".join(buffer)
            try:
                parsed = json.loads(candidate)
            except json.JSONDecodeError:
                buffer = []
                continue
            if isinstance(parsed, dict):
                objects.append(parsed)
            buffer = []
    return objects


def main() -> int:
    if not SHAPES.exists():
        print(f"error: {SHAPES} yok — önce scripts/gen_shapes.py", file=sys.stderr)
        return 2
    shapes = json.loads(SHAPES.read_text(encoding="utf-8"))["shapes"]

    failures = 0
    checked = 0
    for page in PAGES:
        path = ROOT / page
        html = path.read_text(encoding="utf-8")
        blocks = BLOCK.findall(html)
        if not blocks:
            print(f"{page}: data-shape işaretli blok yok", file=sys.stderr)
            failures += 1
            continue
        for names, body in blocks:
            wanted = [name.strip() for name in names.split(",") if name.strip()]
            unknown = [name for name in wanted if name not in shapes]
            if unknown:
                print(f"{page}: bilinmeyen şekil adı: {', '.join(unknown)}", file=sys.stderr)
                failures += 1
                continue
            allowed: set[str] = set()
            for name in wanted:
                allowed |= set(shapes[name]["keys"])
            for obj in json_objects(body):
                checked += 1
                invented = sorted(set(obj) - allowed)
                if invented:
                    failures += 1
                    print(
                        f"{page}: uydurma alan(lar) {invented} — izinli: {sorted(allowed)}",
                        file=sys.stderr,
                    )
                missing = sorted(allowed - set(obj))
                if missing:
                    print(f"{page}: (bilgi) kısaltılmış yanıt, eksik alanlar: {missing}")

    if failures:
        print(f"\n{failures} sorun: sayfa kodla uyuşmuyor", file=sys.stderr)
        return 1
    print(f"{checked} JSON nesnesi kodla uyuşuyor")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

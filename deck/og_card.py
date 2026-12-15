"""Sosyal paylaşım kartı (Open Graph) üretir: 1200×630, iki dil.

    python3 deck/og_card.py

Site paletiyle aynı: koyu zemin #0b1514, mürekkep #e7f2ef, vurgu #7fd9c4.
Kart, sayfanın ilk ekranındaki tezi taşır — küçük önizlemede okunacak kadar az kelime.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1200, 630
BG = (11, 21, 20)
INK = (231, 242, 239)
MUTED = (150, 170, 165)
ACCENT = (127, 217, 196)
RULE = (32, 54, 49)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

CARDS = {
    "tr": {
        "headline": ["Kayıt defteri", "dokümantasyon değil."],
        "sub": "docket — imzalı manifest, kapıda sekiz kontrol,",
        "sub2": "değiştirilemez denetim defteri",
        "chips": ["docket-server", "docket-sdk", "docket-runner", "docket-evalkit"],
        "url": "ilkerhalil.github.io/agentic-framework-talk",
    },
    "en": {
        "headline": ["A registry is not", "documentation."],
        "sub": "docket — signed manifests, eight checks at the door,",
        "sub2": "an append-only audit ledger",
        "chips": ["docket-server", "docket-sdk", "docket-runner", "docket-evalkit"],
        "url": "ilkerhalil.github.io/agentic-framework-talk",
    },
}


def build(lang: str) -> Path:
    card = CARDS[lang]
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    title_font = ImageFont.truetype(BOLD, 76)
    sub_font = ImageFont.truetype(REGULAR, 30)
    chip_font = ImageFont.truetype(MONO, 22)
    url_font = ImageFont.truetype(MONO, 22)

    # Sol taraftaki vurgu çubuğu
    draw.rectangle([0, 0, 10, HEIGHT], fill=ACCENT)

    x, y = 90, 120
    for line in card["headline"]:
        draw.text((x, y), line, font=title_font, fill=INK)
        y += 92

    # Başlık ile alt satır arasında ince çizgi
    draw.line([(x, y + 24), (x + 420, y + 24)], fill=ACCENT, width=3)

    y += 70
    draw.text((x, y), card["sub"], font=sub_font, fill=MUTED)
    draw.text((x, y + 44), card["sub2"], font=sub_font, fill=MUTED)

    # Paket çipleri (URL ile arasında nefes payı kalsın)
    y += 96
    chip_x = x
    for chip in card["chips"]:
        box = draw.textbbox((0, 0), chip, font=chip_font)
        width = box[2] - box[0]
        draw.rounded_rectangle([chip_x, y, chip_x + width + 34, y + 46], radius=10, outline=RULE, width=2)
        draw.text((chip_x + 17, y + 11), chip, font=chip_font, fill=ACCENT)
        chip_x += width + 52

    draw.text((x, HEIGHT - 64), card["url"], font=url_font, fill=MUTED)

    out = Path(__file__).resolve().parent.parent / "assets" / f"og-{lang}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out, "PNG", optimize=True)
    return out


if __name__ == "__main__":
    for language in CARDS:
        path = build(language)
        print(f"{path} — {path.stat().st_size // 1024} kB")

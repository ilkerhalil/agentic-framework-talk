"""Sunum diyagramları — iki dilde, PIL ile, harici render yığını olmadan.

Palet kullanıcının kendi kimliğiyle aynı: koyu yeşil-siyah, mint vurgu.
Türkçe karakterler için DejaVu Sans şart; İngilizce de aynı fontu kullanır.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1680, 900
INK = (11, 31, 28)
MINT = (144, 224, 208)
PAPER = (250, 252, 251)  # slayt zeminiyle birebir
LINE = (26, 61, 55)
MUTED = (91, 112, 107)
WHITE = (255, 255, 255)
PANEL = (233, 243, 240)
ACCENT_2 = (232, 148, 92)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size)


def canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 14, H], fill=INK)
    return img, draw


def box(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int, int, int],
    title: str,
    sub: str = "",
    *,
    fill: tuple[int, int, int] = WHITE,
    outline: tuple[int, int, int] = LINE,
    title_size: int = 21,
    sub_size: int = 14,
    title_color: tuple[int, int, int] = INK,
    sub_color: tuple[int, int, int] = MUTED,
    width: int = 2,
) -> None:
    draw.rounded_rectangle(xy, radius=12, fill=fill, outline=outline, width=width)
    cx = (xy[0] + xy[2]) // 2
    if sub and sub_size > 0:
        draw.text((cx, xy[1] + 26), title, font=font(title_size, True), fill=title_color, anchor="mm")
        draw.text((cx, xy[1] + 60), sub, font=font(sub_size), fill=sub_color, anchor="mm")
    else:
        draw.text(
            (cx, (xy[1] + xy[3]) // 2),
            title,
            font=font(title_size, True),
            fill=title_color,
            anchor="mm",
        )


def arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    *,
    color: tuple[int, int, int] = LINE,
    width: int = 3,
    head: int = 14,
) -> None:
    (x1, y1), (x2, y2) = start, end
    draw.line([start, end], fill=color, width=width)
    angle = math.atan2(y2 - y1, x2 - x1)
    for delta in (math.radians(158), math.radians(-158)):
        draw.line(
            [(x2, y2), (x2 + head * math.cos(angle + delta), y2 + head * math.sin(angle + delta))],
            fill=color,
            width=width,
        )


PLANES = {
    "tr": {
        "control": "KONTROL DÜZLEMİ",
        "manifest": ("Manifest + sürüm durumu", "draft · validated · active · retired"),
        "gates": ("Kapılar", "8 kontrol; promote kapıyı yeniden koşar"),
        "catalogs": ("Kataloglar", "model fiyatı · araç şeması · ekip kapsamı"),
        "ledger": (
            "Denetim defteri (append-only)",
            "imzalı Merkle kökü · dahil etme + tutarlılık kanıtı",
        ),
        "data": "VERİ DÜZLEMİ",
        "resolve": ("resolve (imzalı)", "sürüm + manifest hash, yerelde doğrulanır"),
        "grant": ("grant (canlı)", "kapsam + TTL; her çağrıda kontrol"),
        "context": ("RunContext — tek kapı", "model sayacı · araç dağıtıcısı"),
        "model": ("Model çağrısı", "bütçe ölçülür"),
        "tool": ("Araç / MCP", "allowlist · scope · drift"),
        "attest": "attestation + journal",
        "band": "evalkit — dataset hash'i, harness sürümü ve regresyon kapısı; "
        "kanıtı registry'nin kendi doğrulayıcısı okur",
    },
    "en": {
        "control": "CONTROL PLANE",
        "manifest": ("Manifest + version state", "draft · validated · active · retired"),
        "gates": ("Gates", "8 checks; promotion re-runs them"),
        "catalogs": ("Catalogs", "model price · tool schema · team scope"),
        "ledger": (
            "Audit ledger (append-only)",
            "signed Merkle root · inclusion + consistency proofs",
        ),
        "data": "DATA PLANE",
        "resolve": ("resolve (signed)", "version + manifest hash, verified locally"),
        "grant": ("grant (live)", "scope + TTL; checked on every call"),
        "context": ("RunContext — the only gate", "model meter · tool dispatcher"),
        "model": ("Model call", "budget is metered"),
        "tool": ("Tool / MCP", "allowlist · scope · drift"),
        "attest": "attestation + journal",
        "band": "evalkit — dataset hash, harness version and the regression gate; "
        "the registry's own verifier reads the evidence",
    },
}

GATE = {
    "tr": {
        "handler": ("handler", "ekip kodu"),
        "complete": "ctx.complete()  →  bütçe ölçer",
        "tool": "ctx.call_tool()  →  denetler",
        "rules": "manifest · grant · fiyat · drift",
        "model": ("Model çağrısı", "fiyat bilinmiyorsa: çalışma yok"),
        "call": ("Araç çağrısı", "allowlist + scope + canlı imza"),
        "mcp": ("MCP aracı", "onaylı şema hash'i ile karşılaştırılır"),
        "cost": ("maliyet", "span + attestation"),
        "red": "red",
        "fail": "Bilinmeyen fiyatlı model, imzasız manifest, süresi geçmiş grant, onaysız araç "
        "şeması: dördü de çalışmayı durdurur.",
        "silent": "Sessiz atlama yok: her karar span'a ve attestation'a yazılır.",
    },
    "en": {
        "handler": ("handler", "team code"),
        "complete": "ctx.complete()  →  meters the budget",
        "tool": "ctx.call_tool()  →  enforces",
        "rules": "manifest · grant · price · drift",
        "model": ("Model call", "unknown price: no run"),
        "call": ("Tool call", "allowlist + scope + live signature"),
        "mcp": ("MCP tool", "compared with the approved schema hash"),
        "cost": ("cost", "span + attestation"),
        "red": "denied",
        "fail": "A model with no price, an unsigned manifest, an expired grant, an unapproved "
        "tool schema: each one stops the run.",
        "silent": "Nothing is skipped silently: every decision lands in a span and the attestation.",
    },
}


def diagram_planes(out: Path, lang: str) -> None:
    """İki düzlem: kontrol (ne çalışabilir) ve veri (çalışan ajan)."""
    L = PLANES[lang]
    img, d = canvas()

    d.rounded_rectangle([48, 40, 800, 700], radius=18, outline=INK, width=3, fill=WHITE)
    d.text((78, 66), L["control"], font=font(16, True), fill=INK)
    d.text((78, 94), "agent-registry", font=font(14), fill=MUTED)

    box(d, (86, 134, 762, 234), *L["manifest"])
    box(d, (86, 256, 762, 356), *L["gates"])
    box(d, (86, 378, 762, 478), *L["catalogs"])
    box(d, (86, 500, 762, 622), *L["ledger"], sub_size=13)

    d.rounded_rectangle([880, 40, 1632, 700], radius=18, outline=INK, width=3, fill=WHITE)
    d.text((910, 66), L["data"], font=font(16, True), fill=INK)
    d.text((910, 94), "agent-registry-sdk · agent-runner", font=font(14), fill=MUTED)

    box(d, (918, 134, 1594, 220), *L["resolve"])
    box(d, (918, 242, 1594, 328), *L["grant"])
    box(d, (918, 364, 1594, 450), *L["context"])
    box(d, (918, 486, 1244, 574), *L["model"], title_size=19)
    box(d, (1268, 486, 1594, 574), *L["tool"], title_size=19)
    box(d, (918, 612, 1594, 658), L["attest"], "", title_size=16)

    arrow(d, (1081, 450), (1081, 482))
    arrow(d, (1431, 450), (1431, 482))
    arrow(d, (1081, 578), (1081, 608))
    arrow(d, (1431, 578), (1431, 608))

    d.rounded_rectangle([48, 722, 1632, 782], radius=12, fill=PANEL, outline=PANEL)
    d.text((840, 752), L["band"], font=font(15), fill=INK, anchor="mm")

    img.save(out)


def diagram_gate(out: Path, lang: str) -> None:
    """Tek kapı: ajan kodu her şeye buradan geçer."""
    L = GATE[lang]
    img, d = canvas()

    box(d, (60, 300, 330, 400), *L["handler"], title_size=22)
    d.rounded_rectangle([400, 232, 800, 470], radius=12, fill=INK, outline=INK, width=2)
    d.text((600, 268), "RunContext", font=font(26, True), fill=MINT, anchor="mm")
    d.text((600, 312), L["complete"], font=font(16), fill=WHITE, anchor="mm")
    d.text((600, 348), L["tool"], font=font(16), fill=WHITE, anchor="mm")
    d.text((600, 404), L["rules"], font=font(14), fill=MINT, anchor="mm")

    box(d, (880, 170, 1290, 268), *L["model"])
    box(d, (880, 300, 1290, 398), *L["call"])
    box(d, (880, 430, 1290, 528), *L["mcp"])
    box(d, (1360, 170, 1620, 268), *L["cost"], title_size=19)
    box(d, (1360, 300, 1620, 398), L["red"], "ToolNotAllowed", title_size=19,
        fill=(252, 235, 226), outline=ACCENT_2, title_color=(140, 60, 20))
    box(d, (1360, 430, 1620, 528), L["red"], "ToolDriftDetected", title_size=19,
        fill=(252, 235, 226), outline=ACCENT_2, title_color=(140, 60, 20))

    arrow(d, (330, 350), (396, 350))
    arrow(d, (800, 300), (876, 222))
    arrow(d, (800, 350), (876, 350))
    arrow(d, (800, 400), (876, 478))
    arrow(d, (1290, 222), (1356, 222))
    arrow(d, (1290, 350), (1356, 350), color=ACCENT_2)
    arrow(d, (1290, 478), (1356, 478), color=ACCENT_2)

    d.rounded_rectangle([60, 600, 1620, 700], radius=12, fill=PANEL, outline=PANEL)
    d.text((840, 630), L["fail"], font=font(16), fill=INK, anchor="mm")
    d.text((840, 664), L["silent"], font=font(15), fill=MUTED, anchor="mm")

    img.save(out)


def _trim(path: Path) -> None:
    """Slaytta başlık ve sol şerit zaten var: görselden kırp."""
    Image.open(path).crop((17, 0, W, 798)).save(path)


if __name__ == "__main__":
    target = Path(__file__).resolve().parent / "assets"
    target.mkdir(exist_ok=True)
    for lang in ("tr", "en"):
        for name, draw in (("planes", diagram_planes), ("gate", diagram_gate)):
            path = target / f"{name}-{lang}.png"
            draw(path, lang)
            _trim(path)
            print(path)

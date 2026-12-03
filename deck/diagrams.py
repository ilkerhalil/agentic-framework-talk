"""Sunum diyagramları — PIL ile, harici render yığını olmadan.

Palet kullanıcının kendi kimliğiyle aynı: koyu yeşil-siyah, mint vurgu.
Türkçe karakterler için DejaVu Sans şart.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1680, 900
INK = (11, 31, 28)
MINT = (144, 224, 208)
PAPER = (247, 250, 249)
LINE = (26, 61, 55)
MUTED = (91, 112, 107)
WHITE = (255, 255, 255)
PANEL = (233, 243, 240)
ACCENT_2 = (232, 148, 92)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size)


def canvas(title: str, subtitle: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 14, H], fill=INK)
    draw.text((54, 44), title, font=font(34, True), fill=INK)
    draw.text((56, 92), subtitle, font=font(17), fill=MUTED)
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
    dashed: bool = False,
    head: int = 14,
) -> None:
    (x1, y1), (x2, y2) = start, end
    if dashed:
        total = math.dist(start, end)
        step = 14
        pos = 0.0
        while pos < total - head:
            a = pos / total
            b = min((pos + step * 0.6) / total, 1.0)
            draw.line(
                [(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a), (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b)],
                fill=color,
                width=width,
            )
            pos += step
    else:
        draw.line([start, end], fill=color, width=width)

    angle = math.atan2(y2 - y1, x2 - x1)
    for delta in (math.radians(158), math.radians(-158)):
        draw.line(
            [
                (x2, y2),
                (x2 + head * math.cos(angle + delta), y2 + head * math.sin(angle + delta)),
            ],
            fill=color,
            width=width,
        )


def caption(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, *, size: int = 14) -> None:
    draw.text(xy, text, font=font(size), fill=MUTED, anchor="mm")


def diagram_planes(out: Path) -> None:
    """İki düzlem: kontrol (ne çalışabilir) ve veri (çalışan ajan)."""
    img, d = canvas(
        "İki düzlem, dört parça",
        "Kontrol düzlemi kararı verir; veri düzlemi o kararın dışına çıkamaz.",
    )

    # Kontrol düzlemi
    d.rounded_rectangle([48, 150, 800, 780], radius=18, outline=INK, width=3, fill=WHITE)
    d.text((78, 176), "KONTROL DÜZLEMİ", font=font(16, True), fill=INK)
    d.text((78, 204), "agent-registry", font=font(14), fill=MUTED)

    box(d, (86, 244, 762, 344), "Manifest + sürüm durumu", "draft · validated · active · retired")
    box(d, (86, 366, 762, 466), "Kapılar", "8 kontrol; promote kapıyı yeniden koşar")
    box(d, (86, 488, 762, 588), "Kataloglar", "model fiyatı · araç şeması · ekip kapsamı")
    box(d, (86, 610, 762, 732), "Denetim defteri (append-only)",
        "imzalı Merkle kökü · dahil etme + tutarlılık kanıtı", sub_size=13)

    # Veri düzlemi
    d.rounded_rectangle([880, 150, 1632, 780], radius=18, outline=INK, width=3, fill=WHITE)
    d.text((910, 176), "VERİ DÜZLEMİ", font=font(16, True), fill=INK)
    d.text((910, 204), "agent-registry-sdk · agent-runner", font=font(14), fill=MUTED)

    box(d, (918, 244, 1594, 330), "resolve (imzalı)", "sürüm + manifest hash, yerelde doğrulanır")
    box(d, (918, 352, 1594, 438), "grant (canlı)", "kapsam + TTL; her çağrıda kontrol")
    box(d, (918, 474, 1594, 560), "RunContext — tek kapı", "model sayacı · araç dağıtıcısı")
    box(d, (918, 596, 1244, 684), "Model çağrısı", "bütçe ölçülür", title_size=19)
    box(d, (1268, 596, 1594, 684), "Araç / MCP", "allowlist · scope · drift", title_size=19)
    box(d, (918, 722, 1594, 768), "attestation + journal", "", title_size=16)

    arrow(d, (1081, 560), (1081, 592), color=LINE, width=3)
    arrow(d, (1431, 560), (1431, 592), color=LINE, width=3)
    arrow(d, (1081, 688), (1081, 718), color=LINE, width=3)
    arrow(d, (1431, 688), (1431, 718), color=LINE, width=3)

    # evalkit
    d.rounded_rectangle([48, 800, 1632, 862], radius=12, fill=PANEL, outline=PANEL)
    d.text(
        (840, 831),
        "evalkit — dataset hash'i, harness sürümü ve regresyon kapısı; kanıtı registry'nin kendi doğrulayıcısı okur",
        font=font(15),
        fill=INK,
        anchor="mm",
    )

    img.save(out)


def diagram_gate(out: Path) -> None:
    """Tek kapı: ajan kodu her şeye buradan geçer."""
    img, d = canvas(
        "Çalışma zamanında tek kapı",
        "Ajan kodu model istemcisine ya da araç tutamacına doğrudan ulaşamaz.",
    )

    box(d, (60, 300, 330, 400), "handler", "ekip kodu", title_size=22)
    d.rounded_rectangle([400, 232, 800, 470], radius=12, fill=INK, outline=INK, width=2)
    d.text((600, 268), "RunContext", font=font(26, True), fill=MINT, anchor="mm")
    d.text((600, 312), "ctx.complete()  →  bütçe ölçer", font=font(16), fill=WHITE, anchor="mm")
    d.text((600, 348), "ctx.call_tool()  →  denetler", font=font(16), fill=WHITE, anchor="mm")
    d.text((600, 404), "manifest · grant · fiyat · drift", font=font(14), fill=MINT, anchor="mm")

    box(d, (880, 170, 1290, 268), "Model çağrısı", "fiyat bilinmiyorsa: çalışma yok")
    box(d, (880, 300, 1290, 398), "Araç çağrısı", "allowlist + scope + canlı imza")
    box(d, (880, 430, 1290, 528), "MCP aracı", "onaylı şema hash'i ile karşılaştırılır")
    box(d, (1360, 170, 1620, 268), "maliyet", "span + attestation", title_size=19)
    box(d, (1360, 300, 1620, 398), "red", "ToolNotAllowed", title_size=19,
        fill=(252, 235, 226), outline=ACCENT_2, title_color=(140, 60, 20))
    box(d, (1360, 430, 1620, 528), "red", "ToolDriftDetected", title_size=19,
        fill=(252, 235, 226), outline=ACCENT_2, title_color=(140, 60, 20))

    arrow(d, (330, 350), (396, 350), color=LINE, width=3)
    arrow(d, (800, 300), (876, 222), color=LINE, width=3)
    arrow(d, (800, 350), (876, 350), color=LINE, width=3)
    arrow(d, (800, 400), (876, 478), color=LINE, width=3)
    arrow(d, (1290, 222), (1356, 222), color=LINE, width=3)
    arrow(d, (1290, 350), (1356, 350), color=ACCENT_2, width=3)
    arrow(d, (1290, 478), (1356, 478), color=ACCENT_2, width=3)

    d.rounded_rectangle([60, 600, 1620, 700], radius=12, fill=PANEL, outline=PANEL)
    d.text(
        (840, 630),
        "Bilinmeyen fiyatlı model, imzasız manifest, süresi geçmiş grant, onaysız araç şeması: dördü de çalışmayı durdurur.",
        font=font(16),
        fill=INK,
        anchor="mm",
    )
    d.text(
        (840, 664),
        "Sessiz atlama yok: her karar span'a ve attestation'a yazılır.",
        font=font(15),
        fill=MUTED,
        anchor="mm",
    )

    img.save(out)


def _trim(path: Path) -> None:
    """Slaytta başlık ve sol şerit zaten var: görselden kırp."""
    img = Image.open(path)
    img.crop((17, 126, W, H)).save(path)


if __name__ == "__main__":
    target = Path(__file__).resolve().parent / "assets"
    target.mkdir(exist_ok=True)
    for name, draw in (("planes.png", diagram_planes), ("gate.png", diagram_gate)):
        draw(target / name)
        _trim(target / name)
    print("ok")

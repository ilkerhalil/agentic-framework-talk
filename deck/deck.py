"""Sunum üretici: 14 slayt, 16:9, DejaVu Sans.

Tasarım kullanıcının kimliğiyle aynı: koyu yeşil-siyah zemin, mint vurgu.
Çalıştır: /tmp/deckenv/bin/python deck.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"

INK = RGBColor(0x0B, 0x1F, 0x1C)
MINT = RGBColor(0x90, 0xE0, 0xD0)
PAPER = RGBColor(0xFA, 0xFC, 0xFB)
SOFT = RGBColor(0xE9, 0xF3, 0xF0)
MUTED = RGBColor(0x5B, 0x70, 0x6B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT = RGBColor(0xE8, 0x94, 0x5C)
LINE = RGBColor(0x1A, 0x3D, 0x37)

SANS = "DejaVu Sans"
MONO = "DejaVu Sans Mono"

W, H = 13.333, 7.5


def _bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _rect(slide, x, y, w, h, color: RGBColor, line: RGBColor | None = None):
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1.25)
    shape.shadow.inherit = False
    style = shape._element.find(qn("p:style"))
    if style is not None:
        shape._element.remove(style)
    return shape


def _text(slide, x, y, w, h, text, *, size=18, bold=False, color=INK, mono=False,
          align=PP_ALIGN.LEFT, spacing=1.0, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = 0
    frame.margin_top = frame.margin_bottom = 0
    lines = text.split("\n")
    for index, line in enumerate(lines):
        para = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        para.alignment = align
        para.line_spacing = spacing
        run = para.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.name = MONO if mono else SANS
        run.font.color.rgb = color
    return box


def _footer(slide, number: int, label: str = "agentic framework") -> None:
    _text(slide, 0.85, 7.02, 6.0, 0.3, label, size=10, color=MUTED)
    _text(slide, 11.4, 7.02, 1.1, 0.3, f"{number:02d}", size=10, color=MUTED, align=PP_ALIGN.RIGHT)


def new_slide(prs, title: str, kicker: str | None = None, number: int = 1):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, PAPER)
    _rect(slide, 0, 0, 0.16, H, INK)
    _text(slide, 0.85, 0.52, 11.0, 0.9, title, size=31, bold=True)
    if kicker:
        _text(slide, 0.87, 1.32, 11.6, 0.5, kicker, size=15, color=MUTED)
    _rect(slide, 0.87, 1.16 if not kicker else 1.86, 0.9, 0.045, MINT)
    _footer(slide, number)
    return slide


def bullets(slide, items, top=2.15, left=0.9, width=11.6, size=19, gap=0.62):
    for index, item in enumerate(items):
        y = top + index * gap
        _rect(slide, left, y + 0.13, 0.11, 0.11, MINT if index % 2 == 0 else LINE)
        _text(slide, left + 0.33, y, width, 0.55, item, size=size, spacing=1.15)


def code(slide, lines, *, top, left=0.9, width=7.4, size=13.5):
    height = 0.34 * len(lines) + 0.4
    _rect(slide, left, top, width, height, SOFT)
    _rect(slide, left, top, 0.06, height, LINE)
    _text(slide, left + 0.32, top + 0.18, width - 0.5, height - 0.3, "\n".join(lines),
          size=size, mono=True, color=INK, spacing=1.25)


def panel(slide, x, y, w, h, title, body, *, fill=SOFT, title_color=INK, body_color=MUTED):
    _rect(slide, x, y, w, h, fill)
    _text(slide, x + 0.35, y + 0.26, w - 0.6, 0.4, title, size=15, bold=True, color=title_color)
    _text(slide, x + 0.35, y + 0.72, w - 0.6, h - 0.9, body, size=13, color=body_color, spacing=1.2)


def kpi(slide, items, top=2.3):
    width = 2.85
    for index, (value, label, note) in enumerate(items):
        x = 0.9 + index * (width + 0.22)
        _rect(slide, x, top, width, 2.5, WHITE, LINE)
        _text(slide, x + 0.3, top + 0.3, width - 0.6, 0.9, value, size=38, bold=True, color=INK)
        _text(slide, x + 0.3, top + 1.25, width - 0.6, 0.4, label, size=13, bold=True)
        _text(slide, x + 0.3, top + 1.68, width - 0.6, 0.6, note, size=11.5, color=MUTED, spacing=1.15)


def picture(slide, path: Path, top: float, max_h: float) -> None:
    """Genişliği sayfaya, yüksekliği kutuya sığdır; yatayda ortala."""
    image = Image.open(path)
    ratio = image.width / image.height
    width = min(W - 1.7, max_h * ratio)
    height = width / ratio
    left = (W - width) / 2
    slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(width))
    assert height <= max_h + 0.01, (height, max_h)


# --------------------------------------------------------------------------- #


def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)

    # 01 — kapak
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, INK)
    _rect(slide, 0.9, 1.55, 0.09, 2.9, MINT)
    _text(slide, 1.3, 1.5, 11.0, 0.5, "AGENTIC FRAMEWORK", size=13, bold=True, color=MINT)
    _text(slide, 1.28, 1.95, 10.8, 1.9, "Ajanlar için\nbir kayıt defteri", size=44, bold=True,
          color=WHITE, spacing=1.05)
    _text(slide, 1.3, 4.05, 10.4, 0.9,
          "Sözleşme → zorlama → kanıt: çalışan bir yönetişim hattı",
          size=19, color=MINT, spacing=1.2)
    _text(slide, 1.3, 5.35, 11.0, 0.4,
          "agent-registry · agent-registry-sdk · agent-runner · evalkit",
          size=13, mono=True, color=WHITE)
    _text(slide, 1.3, 6.45, 11.0, 0.4,
          "İlker Halil Türer  ·  Aralık 2026  ·  4 repo, 444 test, hepsi yeşil",
          size=12, color=MUTED)

    # 02 — problem
    slide = new_slide(prs, "Katalog, çalışma zamanını bağlamıyor",
                      "Üç kırılma aynı yerden geliyor: sözleşme kopyalanıyor.", number=2)
    bullets(slide, [
        "Kayıt defteri “hangi ajan var” der; “bu sürüm gerçekten çalışıyor mu” demez.",
        "Her ekip manifesti kendi kodunda doğrular — kopya sayısı kadar sapma üretir.",
        "Eval sonucu bir dosyadır: kopyalanır, düzenlenir, sonra “kanıt” diye sunulur.",
    ], top=2.3, size=18)
    panel(slide, 0.9, 4.55, 11.55, 1.5,
          "Tez",
          "Registry bir katalog değil, çalışma zamanının tek doğruluk kaynağı ve denetim defteridir.",
          fill=INK, title_color=MINT, body_color=WHITE)

    # 03 — mimari
    slide = new_slide(prs, "İki düzlem, dört parça",
                      "Kontrol düzlemi karar verir; veri düzlemi o kararın dışına çıkamaz.", number=3)
    picture(slide, HERE / "assets" / "planes.png", 1.98, 4.95)

    # 04 — üç sözleşme
    slide = new_slide(prs, "Üç sözleşme", "Her biri farklı bir soruya cevap verir.", number=4)
    cards = [
        ("Manifest", "Hangi sürüm, hangi araçlar,\nhangi veri kapsamı?",
         "sha256 değişmez; resolve imzalı.\nDoğrulayan: runtime (yerelde)."),
        ("Grant", "Bu çalıştırma ne yapabilir,\nne zamana kadar?",
         "Kapsam + TTL, her araç çağrısında.\nDoğrulayan: runner."),
        ("Eval", "Bu sürüm iyi mi?\nKimin ölçümüyle?",
         "Dataset hash + harness sürümü.\nDoğrulayan: registry kapısı."),
    ]
    for index, (title, question, answer) in enumerate(cards):
        x = 0.9 + index * 3.95
        _rect(slide, x, 2.25, 3.7, 3.3, WHITE, LINE)
        _text(slide, x + 0.35, 2.55, 3.0, 0.4, title, size=21, bold=True)
        _text(slide, x + 0.35, 3.1, 3.05, 1.0, question, size=14, color=INK, spacing=1.25)
        _text(slide, x + 0.35, 4.3, 3.05, 1.0, answer, size=12, color=MUTED, spacing=1.25)
    _text(slide, 0.9, 5.9, 11.5, 0.7,
          "Üçü de fail-closed: bilinmeyen fiyat → çalışma yok · imzasız manifest → çalışma yok · "
          "onaysız araç ya da drift → hiçbir araç yok.",
          size=15, color=INK, spacing=1.3)

    # 05 — kapılar
    slide = new_slide(prs, "Sekiz kapı ve değişmez geçmiş",
                      "Sunucu, terfi anında kapıyı yeniden koşar; audit satırı silinemez.", number=5)
    _text(slide, 0.9, 2.2, 11.5, 0.5,
          "draft  →  validated  →  active  →  deprecated  →  retired          (+ blocked)",
          size=17, mono=True, color=INK)
    bullets(slide, [
        "Manifest tek başına yetmez: sürüm ancak kapılardan geçtikten sonra aktifleşir.",
        "Promote, kapıyı istemciye bırakmaz — sunucuda yeniden ölçer.",
        "Audit tablosunda UPDATE/DELETE trigger'la reddedilir; değişiklik Git'ten gelir.",
    ], top=2.95, size=17, gap=0.66)
    code(slide, [
        "$ agent-registry gate --manifest examples/claim-triage.manifest.yaml \\",
        "      --eval-result examples/claim-triage.eval.json",
        "[PASS] eval_evidence  300 cases · sha256:7b1e4c9a2f8d35… · evalkit-1.3.0",
        "[PASS] eval           0.947 ≥ 0.920",
        "RESULT: PASS            (kanıt yoksa: RESULT: FAIL — “no eval result supplied”)",
    ], top=4.82, width=11.5, size=11.5)

    # 06 — tek kapı
    slide = new_slide(prs, "Çalışma zamanında tek kapı",
                      "Ajan kodu model istemcisine ya da araç tutamacına doğrudan ulaşamaz.", number=6)
    picture(slide, HERE / "assets" / "gate.png", 1.98, 4.95)

    # 07 — MCP
    slide = new_slide(prs, "MCP'de adı değil şemayı onayla",
                      "Araç adı sabit kalırken şeması değişebilir: asıl risk orada.", number=7)
    bullets(slide, [
        "Onaylı şema hash'i registry'de (tool_catalog); kopyası mcp.lock.json'da, Git'te görünür.",
        "Canlı şema onaydan saparsa kilit yazılmaz, çalıştırma araç seti oluşmadan durur.",
        "Onaysız araç sessizce geçmez: katalog kaydı yoksa kilit üretilmez.",
    ], top=2.25, size=16.5, gap=0.7, width=5.45)
    code(slide, [
        "kb.search CHANGED",
        "registry approves sha256:2db5826642ab…",
        "live schema hashes to  sha256:31fa4686614f…",
        "",
        "[FAIL] tool_drift: … refuses to write the lock",
    ], top=2.35, left=6.75, width=5.75, size=11.5)
    panel(slide, 0.9, 5.25, 11.55, 1.45,
          "Onay neden iki yerde",
          "Karar registry'de: sahibi, denetim kaydı ve iptal ucu var. Kopya mcp.lock.json'da: "
          "runtime rolü katalogları okuyamaz ve veritabanında kalan bir kilit incelemede görünmez.",
          fill=SOFT, title_color=INK, body_color=MUTED)

    # 08 — kanıt
    slide = new_slide(prs, "Kanıt: kim çalıştı, nasıl bitti, kaça",
                      "Attestation kararı taşır; Merkle kökü defterin değişmediğini gösterir.", number=8)
    bullets(slide, [
        "Her koşu: sürüm + manifest hash + outcome + hata kodu + maliyet.",
        "Sonuç göndermeyen eski istemci 'unknown' olarak yazılır — başarı varsayılmaz.",
        "Kök imzalanır; dahil etme kanıtı “bu satır bu kökte”, tutarlılık kanıtı “dün bugünün ön eki”.",
        "Trigger'ı düşüren süper yönetici bile görünür: kök değişir, kanıt tutmaz.",
    ], top=2.25, size=16.5, gap=0.62, width=11.4)
    code(slide, [
        "agent_registry_attestation_outcomes_total{tenant=\"denizbank\",outcome=\"error\"} 1",
        "agent_registry_region_failovers_total{from=\"eu\",to=\"us\"} 1",
    ], top=5.55, width=11.5, size=11.5)

    # 09 — bölge
    slide = new_slide(prs, "Bölge failover'ı ve drain",
                      "İmza istenen bölgeyi kapsar; hangi bölgenin servis ettiği ayrı alanda.", number=9)
    _text(slide, 0.9, 2.15, 11.5, 0.5,
          "REGION_FAILOVER='{\"eu\": [\"us\"]}'   →   eu  →  us  →  default",
          size=15, mono=True)
    bullets(slide, [
        "Zincir sırayla denenir; cevap served_region + region_chain ile ne olduğunu söyler.",
        "POST …/deployments/{env}/{region}:drain bölgeyi trafikten çıkarır; sıradaki devralır.",
        "Zincir tükenirse 404 + regions_tried: hangi bölgelerin denendiği gizlenmez.",
    ], top=2.85, size=16.5, gap=0.66)
    panel(slide, 0.9, 5.15, 11.55, 1.35,
          "Neden imzayı bölgeye göre değiştirmiyoruz",
          "Eski istemciler region alanını doğruluyor. İmzalı alanı değiştirmek her istemciyi kırardı; "
          "onun yerine served_region imza dışında, açıkça raporlanıyor.",
          fill=WHITE, title_color=INK, body_color=MUTED)

    # 10 — üretimden öğrenme
    slide = new_slide(prs, "Üretimden öğrenme, kanıtla",
                      "İzler vaka adayı üretir; “doğru” kararını insan verir.", number=10)
    bullets(slide, [
        "Runner her koşuyu jurnale yazar: görev, çıktı, durum, maliyet.",
        "Yalnız başarılı koşular vaka olur; beklenen değer modelin kendi cevabından türetilmez.",
        "Etiketsiz vaka görünür kalır ve --fail-on-unlabeled ile CI'yı düşürür.",
    ], top=2.25, size=16.5, gap=0.66, width=5.5)
    code(slide, [
        "$ evalkit import-traces --journal runs.jsonl \\",
        "      --labels labels.json --out cases.jsonl",
        "imported 2 case(s) from 3 run(s) · 1 labelled",
        "  · 1 unlabelled · 1 failed run(s) skipped",
        "",
        "[FAIL] regression gate",
        "success_rate delta -0.2500",
        "! cases that used to pass now fail: ['triage-004']",
    ], top=2.35, left=6.9, width=5.6, size=10)

    panel(slide, 0.9, 5.45, 11.55, 1.25,
          "Neden beklenen değeri model üretmiyor",
          "Kendi cevabını doğru kabul eden bir eval, ölçtüğü şeyle aynı fikirde olur. Etiket insan "
          "işi kalır; etiketsiz vaka sayısı sonuçta görünür.",
          fill=SOFT, title_color=INK, body_color=MUTED)

    # 11 — SDK ayrımı
    slide = new_slide(prs, "İstemci sözleşmesi ayrı paket",
                      "Ajan konteynerine sunucu yığını koymak, tedarik zincirini büyütmekten başka işe yaramaz.",
                      number=11)
    panel(slide, 0.9, 2.25, 5.55, 1.75, "agent-registry — kontrol düzlemi",
          "fastapi · uvicorn · psycopg · postgres", fill=SOFT, title_color=INK, body_color=MUTED)
    panel(slide, 6.85, 2.25, 5.6, 1.75, "agent-registry-sdk — istemci",
          "pydantic · cryptography", fill=INK, title_color=MINT, body_color=WHITE)
    bullets(slide, [
        "Registry 1028 satırı shim'e indirdi; eski import yolları çalışmaya devam ediyor.",
        "İmzalanan gövdeyi üreten tek fonksiyon SDK'da: sunucu ve istemci ayrışamaz.",
        "İki tüketici venv'inde fastapi/psycopg yok; CI süresi 25–30 sn.",
    ], top=4.35, size=16, gap=0.66)

    # 12 — sayılar
    slide = new_slide(prs, "Bugünkü tablo", "Dördü de public, dördü de yeşil.", number=12)
    kpi(slide, [
        ("356", "agent-registry", "kontrol düzlemi,\n6 atlanan test"),
        ("10", "agent-registry-sdk", "istemci sözleşmesi,\nikibağımlılık"),
        ("44", "agent-runner", "zorlama,\n%94 kapsam"),
        ("34", "evalkit", "kanıt üretimi,\n%93 kapsam"),
    ])
    _text(slide, 0.9, 5.35, 11.5, 0.6,
          "444 test · dört CI hattı · registry imajı Docker'da derlenip duman testinden geçiyor",
          size=17, color=INK)
    _text(slide, 0.9, 5.95, 11.5, 0.6,
          "Her repo tek komutla kuruluyor: uv sync && uv run pytest",
          size=14, color=MUTED, mono=True)

    # 13 — dürüst sınırlar
    slide = new_slide(prs, "Dürüst sınırlar", "Sunumun en önemli slaytı: neyin eksik olduğu.", number=13)
    bullets(slide, [
        "Tutarlılık kanıtı var, şeffaflık log sunucusu yok: kökü biz yayımlıyoruz, dışarıdan gözlemci yok.",
        "Merkle ağacı tüm satırlar üzerinden yeniden hesaplanıyor; milyonlarca satırda artımlı yapı gerekir.",
        "Bölge failover'ı mantıksal: veri replikasyonu ve çok bölgeli DB kapsam dışı.",
        "PyPI yayını hazır ama bekliyor: trusted publisher tanımı ve v0.1.0 etiketi senin elinde.",
        "MCP onayı katalogda; politika motoru (kim, hangi araç, hangi saatte) ayrı bir iş.",
    ], top=2.2, size=15.5, gap=0.78)

    # 14 — kapanış
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, INK)
    _rect(slide, 0.9, 1.7, 0.09, 2.2, MINT)
    _text(slide, 1.3, 1.62, 10.5, 0.4, "TEK CÜMLE", size=12, bold=True, color=MINT)
    _text(slide, 1.28, 2.05, 10.6, 1.9,
          "Sözleşmeyi yaz, çalışma\nzamanında zorla, kanıtı imzala.",
          size=32, bold=True, color=WHITE, spacing=1.2)
    _text(slide, 1.3, 4.55, 11.0, 1.6,
          "github.com/ilkerhalil/agent-registry\n"
          "github.com/ilkerhalil/agent-registry-sdk\n"
          "github.com/ilkerhalil/agent-runner\n"
          "github.com/ilkerhalil/evalkit",
          size=13, mono=True, color=MINT, spacing=1.35)
    _text(slide, 1.3, 6.55, 11.0, 0.4, "Sorular · İlker Halil Türer", size=14, color=MUTED)

    OUT.mkdir(exist_ok=True)
    target = OUT / "agentic-governance-tr.pptx"
    prs.save(target)
    return target


if __name__ == "__main__":
    print(build())

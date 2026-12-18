"""Sunum üretici: 14 slayt, 16:9, iki dil (tr/en), DejaVu Sans.

Tasarım kullanıcının kimliğiyle aynı: koyu yeşil-siyah zemin, mint vurgu.

Çalıştır:
    /tmp/deckenv/bin/python deck/build.py            # ikisi
    /tmp/deckenv/bin/python deck/build.py en         # yalnız İngilizce
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"

INK = RGBColor(0x0B, 0x1F, 0x1C)
MINT = RGBColor(0x90, 0xE0, 0xD0)
PAPER = RGBColor(0xFA, 0xFC, 0xFB)
SOFT = RGBColor(0xE9, 0xF3, 0xF0)
MUTED = RGBColor(0x5B, 0x70, 0x6B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

SANS = "DejaVu Sans"
MONO = "DejaVu Sans Mono"

W, H = 13.333, 7.5

TEXT: dict[str, dict] = {
    "tr": {
        "cover_kicker": "DOCKET",
        "cover_title": "Ajanlar için\nbir kayıt defteri",
        "cover_sub": "Sözleşme → zorlama → kanıt: çalışan bir yönetişim hattı",
        "cover_chips": "docket · docket-sdk · docket-runner · docket-evalkit",
        "cover_meta": "İlker Halil Türer  ·  Aralık 2026  ·  4 repo, 458 test, hepsi yeşil",
        "footer": "docket",
        "s2_title": "Katalog, çalışma zamanını bağlamıyor",
        "s2_kicker": "Üç kırılma aynı yerden geliyor: sözleşme kopyalanıyor.",
        "s2_bullets": [
            "Kayıt defteri “hangi ajan var” der; “bu sürüm gerçekten çalışıyor mu” demez.",
            "Her ekip manifesti kendi kodunda doğrular — kopya sayısı kadar sapma üretir.",
            "Eval sonucu bir dosyadır: kopyalanır, düzenlenir, sonra “kanıt” diye sunulur.",
        ],
        "thesis_title": "Tez",
        "thesis_body": "Registry bir katalog değil, çalışma zamanının tek doğruluk kaynağı ve "
        "denetim defteridir.",
        "s3_title": "İki düzlem, dört parça",
        "s3_kicker": "Kontrol düzlemi karar verir; veri düzlemi o kararın dışına çıkamaz.",
        "s4_title": "Üç sözleşme",
        "s4_kicker": "Her biri farklı bir soruya cevap verir.",
        "s4_cards": [
            ("Manifest", "Hangi sürüm, hangi araçlar,\nhangi veri kapsamı?",
             "sha256 değişmez; resolve imzalı.\nDoğrulayan: runtime (yerelde)."),
            ("Grant", "Bu çalıştırma ne yapabilir,\nne zamana kadar?",
             "Kapsam + TTL, her araç çağrısında.\nDoğrulayan: runner."),
            ("Eval", "Bu sürüm iyi mi?\nKimin ölçümüyle?",
             "Dataset hash + harness sürümü.\nDoğrulayan: registry kapısı."),
        ],
        "s4_footer": "Üçü de fail-closed: bilinmeyen fiyat → çalışma yok · imzasız manifest → "
        "çalışma yok · onaysız araç ya da drift → hiçbir araç yok.",
        "s5_title": "On iki kapı ve değişmez geçmiş",
        "s5_kicker": "Sunucu, terfi anında kapıyı yeniden koşar; audit satırı silinemez.",
        "s5_lifecycle": "draft  →  validated  →  active  →  deprecated  →  retired          (+ blocked)",
        "s5_bullets": [
            "Manifest tek başına yetmez: sürüm ancak kapılardan geçtikten sonra aktifleşir.",
            "Promote, kapıyı istemciye bırakmaz — sunucuda yeniden ölçer.",
            "Audit tablosunda UPDATE/DELETE trigger'la reddedilir; değişiklik Git'ten gelir.",
        ],
        "s5_code": [
            "$ docket gate --manifest examples/claim-triage.manifest.yaml \\",
            "      --eval-result examples/claim-triage.eval.json",
            "[PASS] eval_evidence  300 cases · sha256:7b1e4c9a2f8d35… · docket-evalkit-0.1.1",
            "[PASS] eval           0.947 ≥ 0.920",
            "RESULT: PASS        (kanıt yoksa: FAIL — “no eval result supplied”)",
        ],
        "s6_title": "Çalışma zamanında tek kapı",
        "s6_kicker": "Ajan kodu model istemcisine ya da araç tutamacına doğrudan ulaşamaz.",
        "s7_title": "MCP'de adı değil şemayı onayla",
        "s7_kicker": "Araç adı sabit kalırken şeması değişebilir: asıl risk orada.",
        "s7_bullets": [
            "Onaylı şema hash'i registry'de (tool_catalog); kopyası mcp.lock.json'da, Git'te görünür.",
            "Canlı şema onaydan saparsa kilit yazılmaz, çalıştırma araç seti oluşmadan durur.",
            "Onaysız araç sessizce geçmez: katalog kaydı yoksa kilit üretilmez.",
        ],
        "s7_code": [
            "kb.search CHANGED",
            "registry approves sha256:2db5826642ab…",
            "live schema hashes to  sha256:31fa4704614f…",
            "",
            "[FAIL] tool_drift: … refuses to write the lock",
        ],
        "s7_panel_title": "Onay neden iki yerde",
        "s7_panel_body": "Karar registry'de: sahibi, denetim kaydı ve iptal ucu var. Kopya "
        "mcp.lock.json'da: runtime rolü katalogları okuyamaz ve veritabanında kalan bir kilit "
        "incelemede görünmez.",
        "s8_title": "Kanıt: kim çalıştı, nasıl bitti, kaça",
        "s8_kicker": "Attestation kararı taşır; Merkle kökü defterin değişmediğini gösterir.",
        "s8_bullets": [
            "Her koşu: sürüm + manifest hash + outcome + hata kodu + maliyet.",
            "Sonuç göndermeyen eski istemci 'unknown' olarak yazılır — başarı varsayılmaz.",
            "Kök imzalanır; dahil etme kanıtı “bu satır bu kökte”, tutarlılık kanıtı “dün bugünün "
            "ön eki”.",
            "Trigger'ı düşüren süper yönetici bile görünür: kök değişir, kanıt tutmaz.",
        ],
        "s8_size": 16.5,
        "s8_gap": 0.62,
        "s8_code": [
            'agent_registry_attestation_outcomes_total{tenant="denizbank",outcome="error"} 1',
            'agent_registry_region_failovers_total{from="eu",to="us"} 1',
        ],
        "s9_title": "Bölge failover'ı ve drain",
        "s9_kicker": "İmza istenen bölgeyi kapsar; hangi bölgenin servis ettiği ayrı alanda.",
        "s9_chain": "REGION_FAILOVER='{\"eu\": [\"us\"]}'   →   eu  →  us  →  default",
        "s9_bullets": [
            "Zincir sırayla denenir; cevap served_region + region_chain ile ne olduğunu söyler.",
            "POST …/deployments/{env}/{region}:drain bölgeyi trafikten çıkarır; sıradaki devralır.",
            "Zincir tükenirse 404 + regions_tried: hangi bölgelerin denendiği gizlenmez.",
        ],
        "s9_panel_title": "Neden imzayı bölgeye göre değiştirmiyoruz",
        "s9_panel_body": "Eski istemciler region alanını doğruluyor. İmzalı alanı değiştirmek her "
        "istemciyi kırardı; onun yerine served_region imza dışında, açıkça raporlanıyor.",
        "s10_title": "Üretimden öğrenme, kanıtla",
        "s10_kicker": "İzler vaka adayı üretir; “doğru” kararını insan verir.",
        "s10_bullets": [
            "Runner her koşuyu jurnale yazar: görev, çıktı, durum, maliyet.",
            "Yalnız başarılı koşular vaka olur; beklenen değer modelin kendi cevabından türetilmez.",
            "Etiketsiz vaka görünür kalır ve --fail-on-unlabeled ile CI'yı düşürür.",
        ],
        "s10_code": [
            "$ docket-evalkit import-traces --journal runs.jsonl \\",
            "      --labels labels.json --out cases.jsonl",
            "imported 2 case(s) from 3 run(s) · 1 labelled",
            "  · 1 unlabelled · 1 failed run(s) skipped",
            "",
            "[FAIL] regression gate",
            "success_rate delta -0.2500",
            "! cases that used to pass now fail: ['triage-004']",
        ],
        "s10_size": 16.5,
        "s10_gap": 0.66,
        "s10_panel_title": "Neden beklenen değeri model üretmiyor",
        "s10_panel_body": "Kendi cevabını doğru kabul eden bir eval, ölçtüğü şeyle aynı fikirde "
        "olur. Etiket insan işi kalır; etiketsiz vaka sayısı sonuçta görünür.",
        "s11_title": "İstemci sözleşmesi ayrı paket",
        "s11_kicker": "Ajan konteynerine sunucu yığını koymak, tedarik zincirini büyütmekten "
        "başka işe yaramaz.",
        "s11_panels": [
            ("docket-server — kontrol düzlemi", "fastapi · uvicorn · psycopg · postgres"),
            ("docket-sdk — istemci", "pydantic · cryptography"),
        ],
        "s11_bullets": [
            "Registry 1028 satırı shim'e indirdi; eski import yolları çalışmaya devam ediyor.",
            "İmzalanan gövdeyi üreten tek fonksiyon SDK'da: sunucu ve istemci ayrışamaz.",
            "İki tüketici venv'inde fastapi/psycopg yok; CI süresi 25–30 sn.",
        ],
        "s12_title": "Bugünkü tablo",
        "s12_kicker": "Dördü de public, dördü de yeşil.",
        "s12_kpis": [
            ("708", "docket-server", "kontrol düzlemi,\n6 atlanan test"),
            ("39", "docket-sdk", "istemci sözleşmesi,\nikibağımlılık"),
            ("62", "docket-runner", "zorlama,\n%94 kapsam"),
            ("34", "docket-evalkit", "kanıt üretimi,\n%92 kapsam"),
        ],
        "s12_line": "843 test · dört CI hattı · registry imajı Docker'da derlenip duman testinden "
        "geçiyor",
        "s12_mono": "Her repo tek komutla kuruluyor: uv sync && uv run pytest",
        "s13_title": "Dürüst sınırlar",
        "s13_kicker": "Sunumun en önemli slaytı: neyin eksik olduğu.",
        "s13_bullets": [
            "Tutarlılık kanıtı var, şeffaflık log sunucusu yok: kökü biz yayımlıyoruz, dışarıdan "
            "gözlemci yok.",
            "Merkle kökü 0.7.2'den beri kalıcı düğümlerle O(log n); dış gözlemci, imzalı checkpoint "
            "ve gossip yok.",
            "Bölge failover'ı mantıksal: veri replikasyonu ve çok bölgeli DB kapsam dışı.",
            "PyPI'da dört paket var (evalkit 0.1.2, sdk 0.2.0, runner 0.1.4, server 0.10.1); npm paketi hâlâ "
            "yayımlanmadı — org ve granular token senin elinde.",
            "MCP sunucusu kayıtlı ve iptal edilebilir; iptal edilmiş sunucu terfide düşer. Kapı "
            "terfide koşar: onaylıyken terfi etmiş sürüm iptalden sonra çalışmaya devam eder.",
        ],
        "s14_kicker": "TEK CÜMLE",
        "s14_title": "Sözleşmeyi yaz, çalışma\nzamanında zorla, kanıtı imzala.",
        "s14_meta": "Sorular · İlker Halil Türer",
    },
    "en": {
        "cover_kicker": "DOCKET",
        "cover_title": "A registry for\nyour agents",
        "cover_sub": "Contracts → enforcement → evidence: a governance line that actually runs",
        "cover_chips": "docket · docket-sdk · docket-runner · docket-evalkit",
        "cover_meta": "İlker Halil Türer  ·  December 2026  ·  4 repos, 458 tests, all green",
        "footer": "docket",
        "s2_title": "A catalog does not bind the runtime",
        "s2_kicker": "Three failures, one root cause: the contract gets copied.",
        "s2_bullets": [
            "The registry answers “which agents exist”, never “is this version actually running”.",
            "Every team re-validates the manifest in its own code — one deviation per copy.",
            "An eval result is a file: copied, edited, then presented as evidence.",
        ],
        "thesis_title": "Thesis",
        "thesis_body": "The registry is not a catalog: it is the runtime's single source of truth "
        "and its audit ledger.",
        "s3_title": "Two planes, four parts",
        "s3_kicker": "The control plane decides; the data plane cannot step outside that decision.",
        "s4_title": "Three contracts",
        "s4_kicker": "Each one answers a different question.",
        "s4_cards": [
            ("Manifest", "Which version, which tools,\nwhich data scopes?",
             "The sha256 never moves; resolve is signed.\nVerified by: the runtime, locally."),
            ("Grant", "What may this run do,\nand until when?",
             "Scope + TTL, on every tool call.\nVerified by: the runner."),
            ("Eval", "Is this version good?\nMeasured by whom?",
             "Dataset hash + harness version.\nVerified by: the registry gate."),
        ],
        "s4_footer": "All three fail closed: unknown price → no run · unsigned manifest → no run · "
        "unapproved tool or drift → no tools at all.",
        "s5_title": "Twelve gates and a history nobody can edit",
        "s5_kicker": "The server re-runs the gate at promotion; audit rows cannot be deleted.",
        "s5_lifecycle": "draft  →  validated  →  active  →  deprecated  →  retired          (+ blocked)",
        "s5_bullets": [
            "A manifest alone is not enough: a version goes active only after the gates pass.",
            "Promotion does not trust the client — the server measures again.",
            "UPDATE/DELETE on the audit table is rejected by triggers; changes come from Git.",
        ],
        "s5_code": [
            "$ docket gate --manifest examples/claim-triage.manifest.yaml \\",
            "      --eval-result examples/claim-triage.eval.json",
            "[PASS] eval_evidence  300 cases · sha256:7b1e4c9a2f8d35… · docket-evalkit-0.1.1",
            "[PASS] eval           0.947 ≥ 0.920",
            "RESULT: PASS        (no evidence: FAIL — “no eval result supplied”)",
        ],
        "s6_title": "One gate at run time",
        "s6_kicker": "Agent code cannot reach a model client or a tool handle directly.",
        "s7_title": "Approve the MCP schema, not the name",
        "s7_kicker": "A tool's name can stay the same while its schema changes: that is the risk.",
        "s7_bullets": [
            "The approved schema hash lives in the registry (tool_catalog); a copy sits in "
            "mcp.lock.json, visible in Git.",
            "If the live schema drifts from the approval, no lock is written and the run stops "
            "before it builds a tool set.",
            "An unapproved tool never slips through: no catalog row, no lock.",
        ],
        "s7_code": [
            "kb.search CHANGED",
            "registry approves sha256:2db5826642ab…",
            "live schema hashes to  sha256:31fa4704614f…",
            "",
            "[FAIL] tool_drift: … refuses to write the lock",
        ],
        "s7_panel_title": "Why the approval lives in two places",
        "s7_panel_body": "The decision is in the registry: an owner, an audit trail and a revoke "
        "endpoint. The copy is in mcp.lock.json: the runtime role cannot read catalogs, and a lock "
        "left in a database is invisible in review.",
        "s8_title": "Evidence: who ran it, how it ended, at what cost",
        "s8_kicker": "Attestation carries the outcome; the Merkle root shows the ledger did not "
        "move.",
        "s8_bullets": [
            "Every run: version + manifest hash + outcome + error code + cost.",
            "An old client that reports no outcome is recorded as 'unknown' — success is never "
            "assumed.",
            "The root is signed: an inclusion proof says “this row is in this root”, a consistency "
            "proof says “yesterday is a prefix of today”.",
            "Even a superuser who drops a trigger becomes visible: the root changes and the proof "
            "stops verifying.",
        ],
        "s8_size": 15,
        "s8_gap": 0.86,
        "s8_code": [
            'agent_registry_attestation_outcomes_total{tenant="denizbank",outcome="error"} 1',
            'agent_registry_region_failovers_total{from="eu",to="us"} 1',
        ],
        "s9_title": "Region failover and drain",
        "s9_kicker": "The signature covers the requested region; which region served it is reported "
        "separately.",
        "s9_chain": "REGION_FAILOVER='{\"eu\": [\"us\"]}'   →   eu  →  us  →  default",
        "s9_bullets": [
            "The chain is tried in order; the response says what happened via served_region and "
            "region_chain.",
            "POST …/deployments/{env}/{region}:drain takes a region out of rotation; the next "
            "entry takes over.",
            "If the chain runs out: 404 + regions_tried — which regions were tried is not hidden.",
        ],
        "s9_panel_title": "Why the signature does not follow the region",
        "s9_panel_body": "Old clients verify the region field. Changing the signed payload would "
        "break every client; instead served_region is reported outside the signature, explicitly.",
        "s10_title": "Learning from production, with evidence",
        "s10_kicker": "Traces propose cases; a human decides what “correct” means.",
        "s10_bullets": [
            "The runner journals every run: task, output, status, cost.",
            "Only successful runs become cases; the expected value is never taken from the model's "
            "own answer.",
            "An unlabelled case stays visible and fails CI with --fail-on-unlabeled.",
        ],
        "s10_code": [
            "$ docket-evalkit import-traces --journal runs.jsonl \\",
            "      --labels labels.json --out cases.jsonl",
            "imported 2 case(s) from 3 run(s) · 1 labelled",
            "  · 1 unlabelled · 1 failed run(s) skipped",
            "",
            "[FAIL] regression gate",
            "success_rate delta -0.2500",
            "! cases that used to pass now fail: ['triage-004']",
        ],
        "s10_size": 15,
        "s10_gap": 0.9,
        "s10_panel_title": "Why the model does not write the expected value",
        "s10_panel_body": "An eval that accepts the model's own answer just agrees with the thing "
        "it measures. Labelling stays human; the number of unlabelled cases is reported.",
        "s11_title": "The client contract is its own package",
        "s11_kicker": "Shipping the server stack into an agent container only grows the supply "
        "chain.",
        "s11_panels": [
            ("docket-server — control plane", "fastapi · uvicorn · psycopg · postgres"),
            ("agent-registry-sdk — client", "pydantic · cryptography"),
        ],
        "s11_bullets": [
            "The registry shrank 1028 lines into shims; old import paths keep working.",
            "The single function that builds the signed body lives in the SDK: server and client "
            "cannot drift.",
            "No fastapi/psycopg in either consumer venv; CI runs in 25–30 s.",
        ],
        "s12_title": "Where we stand today",
        "s12_kicker": "All four are public, all four are green.",
        "s12_kpis": [
            ("708", "docket-server", "control plane,\n6 skipped tests"),
            ("39", "docket-sdk", "client contract,\ntwo dependencies"),
            ("62", "docket-runner", "enforcement,\n94% coverage"),
            ("34", "docket-evalkit", "evidence,\n92% coverage"),
        ],
        "s12_line": "843 tests · four CI pipelines · the registry image builds and passes a smoke "
        "test in Docker",
        "s12_mono": "Each repo installs with one command: uv sync && uv run pytest",
        "s13_title": "Honest limits",
        "s13_kicker": "The most important slide: what is missing.",
        "s13_bullets": [
            "A consistency proof exists, a transparency log does not: we publish the root, no "
            "outside observer watches it.",
            "The Merkle root is O(log n) from stored nodes since 0.7.2; an outside witness, signed "
            "checkpoints and gossip do not exist yet.",
            "Region failover is logical: data replication and multi-region databases are out of "
            "scope.",
            "PyPI has all four packages (evalkit 0.1.2, sdk 0.2.0, runner 0.1.4, server 0.10.1); the npm package "
            "is still unpublished — the org and a granular token are yours to create.",
            "The MCP server is recorded and revocable, and a revoked one fails the gate at promotion. "
            "A gate runs at promotion: a version promoted under approval keeps running after revocation.",
        ],
        "s14_kicker": "ONE SENTENCE",
        "s14_title": "Write the contract, enforce it\nat run time, sign the evidence.",
        "s14_meta": "Questions · İlker Halil Türer",
    },
}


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
    for index, line in enumerate(text.split("\n")):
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


def _footer(slide, number: int, label: str) -> None:
    _text(slide, 0.85, 7.02, 6.0, 0.3, label, size=10, color=MUTED)
    _text(slide, 11.4, 7.02, 1.1, 0.3, f"{number:02d}", size=10, color=MUTED, align=PP_ALIGN.RIGHT)


def new_slide(prs, title: str, kicker: str, number: int, footer: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, PAPER)
    _rect(slide, 0, 0, 0.16, H, INK)
    size = 31 if len(title) <= 46 else 26
    _text(slide, 0.85, 0.52, 11.0, 0.9, title, size=size, bold=True)
    _text(slide, 0.87, 1.32, 11.6, 0.5, kicker, size=15, color=MUTED)
    _rect(slide, 0.87, 1.86, 0.9, 0.045, MINT)
    _footer(slide, number, footer)
    return slide


def bullets(slide, items, top=2.15, left=0.9, width=11.6, size=19, gap=0.62):
    for index, item in enumerate(items):
        y = top + index * gap
        _rect(slide, left, y + 0.13, 0.11, 0.11, MINT if index % 2 == 0 else INK)
        _text(slide, left + 0.33, y, width, 0.55, item, size=size, spacing=1.15)


def code(slide, lines, *, top, left=0.9, width=7.4, size=13.5):
    height = 0.34 * len(lines) + 0.4
    _rect(slide, left, top, width, height, SOFT)
    _rect(slide, left, top, 0.06, height, INK)
    _text(slide, left + 0.32, top + 0.18, width - 0.5, height - 0.3, "\n".join(lines),
          size=size, mono=True, color=INK, spacing=1.25)


def panel(slide, x, y, w, h, title, body, *, fill=SOFT, title_color=INK, body_color=MUTED):
    _rect(slide, x, y, w, h, fill)
    _text(slide, x + 0.35, y + 0.26, w - 0.6, 0.4, title, size=15, bold=True, color=title_color)
    _text(slide, x + 0.35, y + 0.72, w - 0.6, h - 0.9, body, size=13, color=body_color,
          spacing=1.2)


def kpi(slide, items, top=2.3):
    width = 2.85
    for index, (value, label, note) in enumerate(items):
        x = 0.9 + index * (width + 0.22)
        _rect(slide, x, top, width, 2.5, WHITE, INK)
        _text(slide, x + 0.3, top + 0.3, width - 0.6, 0.9, value, size=38, bold=True, color=INK)
        _text(slide, x + 0.3, top + 1.25, width - 0.6, 0.4, label, size=13, bold=True)
        _text(slide, x + 0.3, top + 1.68, width - 0.6, 0.6, note, size=11.5, color=MUTED,
              spacing=1.15)


def picture(slide, path: Path, top: float, max_h: float) -> None:
    image = Image.open(path)
    ratio = image.width / image.height
    width = min(W - 1.7, max_h * ratio)
    height = width / ratio
    left = (W - width) / 2
    slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(width))
    assert height <= max_h + 0.01, (height, max_h)


def build(lang: str) -> Path:
    t = TEXT[lang]
    footer = t["footer"]
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)

    # 01 — kapak
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, INK)
    _rect(slide, 0.9, 1.55, 0.09, 2.9, MINT)
    _text(slide, 1.3, 1.5, 11.0, 0.5, t["cover_kicker"], size=13, bold=True, color=MINT)
    _text(slide, 1.28, 1.95, 10.8, 1.9, t["cover_title"], size=44, bold=True, color=WHITE,
          spacing=1.05)
    _text(slide, 1.3, 4.05, 10.4, 0.9, t["cover_sub"], size=19, color=MINT, spacing=1.2)
    _text(slide, 1.3, 5.35, 11.0, 0.4, t["cover_chips"], size=13, mono=True, color=WHITE)
    _text(slide, 1.3, 6.45, 11.0, 0.4, t["cover_meta"], size=12, color=MUTED)

    # 02 — problem
    slide = new_slide(prs, t["s2_title"], t["s2_kicker"], 2, footer)
    bullets(slide, t["s2_bullets"], top=2.3, size=18)
    panel(slide, 0.9, 4.55, 11.55, 1.5, t["thesis_title"], t["thesis_body"],
          fill=INK, title_color=MINT, body_color=WHITE)

    # 03 — mimari
    slide = new_slide(prs, t["s3_title"], t["s3_kicker"], 3, footer)
    picture(slide, HERE / "assets" / f"planes-{lang}.png", 1.98, 4.95)

    # 04 — üç sözleşme
    slide = new_slide(prs, t["s4_title"], t["s4_kicker"], 4, footer)
    for index, (title, question, answer) in enumerate(t["s4_cards"]):
        x = 0.9 + index * 3.95
        _rect(slide, x, 2.25, 3.7, 3.3, WHITE, INK)
        _text(slide, x + 0.35, 2.55, 3.0, 0.4, title, size=21, bold=True)
        _text(slide, x + 0.35, 3.1, 3.05, 1.0, question, size=14, color=INK, spacing=1.25)
        _text(slide, x + 0.35, 4.3, 3.05, 1.0, answer, size=12, color=MUTED, spacing=1.25)
    _text(slide, 0.9, 5.9, 11.5, 0.7, t["s4_footer"], size=15, color=INK, spacing=1.3)

    # 05 — kapılar
    slide = new_slide(prs, t["s5_title"], t["s5_kicker"], 5, footer)
    _text(slide, 0.9, 2.2, 11.5, 0.5, t["s5_lifecycle"], size=17, mono=True, color=INK)
    bullets(slide, t["s5_bullets"], top=2.95, size=17, gap=0.66)
    code(slide, t["s5_code"], top=4.82, width=11.5, size=12)

    # 06 — tek kapı
    slide = new_slide(prs, t["s6_title"], t["s6_kicker"], 6, footer)
    picture(slide, HERE / "assets" / f"gate-{lang}.png", 1.98, 4.95)

    # 07 — MCP
    slide = new_slide(prs, t["s7_title"], t["s7_kicker"], 7, footer)
    bullets(slide, t["s7_bullets"], top=2.25, size=16.5, gap=0.7, width=5.45)
    code(slide, t["s7_code"], top=2.35, left=6.75, width=5.75, size=11.5)
    panel(slide, 0.9, 5.25, 11.55, 1.45, t["s7_panel_title"], t["s7_panel_body"])

    # 08 — kanıt
    slide = new_slide(prs, t["s8_title"], t["s8_kicker"], 8, footer)
    bullets(slide, t["s8_bullets"], top=2.2, size=t["s8_size"], gap=t["s8_gap"], width=11.4)
    code(slide, t["s8_code"], top=5.55, width=11.5, size=11.5)

    # 09 — bölge
    slide = new_slide(prs, t["s9_title"], t["s9_kicker"], 9, footer)
    _text(slide, 0.9, 2.15, 11.5, 0.5, t["s9_chain"], size=15, mono=True)
    bullets(slide, t["s9_bullets"], top=2.85, size=16.5, gap=0.66)
    panel(slide, 0.9, 5.15, 11.55, 1.35, t["s9_panel_title"], t["s9_panel_body"],
          fill=WHITE)

    # 10 — üretimden öğrenme
    slide = new_slide(prs, t["s10_title"], t["s10_kicker"], 10, footer)
    bullets(slide, t["s10_bullets"], top=2.25, size=t["s10_size"], gap=t["s10_gap"], width=5.5)
    code(slide, t["s10_code"], top=2.35, left=6.9, width=5.6, size=10.5)
    panel(slide, 0.9, 5.45, 11.55, 1.25, t["s10_panel_title"], t["s10_panel_body"])

    # 11 — SDK ayrımı
    slide = new_slide(prs, t["s11_title"], t["s11_kicker"], 11, footer)
    left_panel, right_panel = t["s11_panels"]
    panel(slide, 0.9, 2.25, 5.55, 1.75, left_panel[0], left_panel[1], fill=SOFT)
    panel(slide, 6.85, 2.25, 5.6, 1.75, right_panel[0], right_panel[1], fill=INK,
          title_color=MINT, body_color=WHITE)
    bullets(slide, t["s11_bullets"], top=4.35, size=16, gap=0.66)

    # 12 — sayılar
    slide = new_slide(prs, t["s12_title"], t["s12_kicker"], 12, footer)
    kpi(slide, t["s12_kpis"])
    _text(slide, 0.9, 5.35, 11.5, 0.6, t["s12_line"], size=17, color=INK)
    _text(slide, 0.9, 5.95, 11.5, 0.6, t["s12_mono"], size=14, color=MUTED, mono=True)

    # 13 — dürüst sınırlar
    slide = new_slide(prs, t["s13_title"], t["s13_kicker"], 13, footer)
    bullets(slide, t["s13_bullets"], top=2.2, size=15.5, gap=0.78)

    # 14 — kapanış
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _bg(slide, INK)
    _rect(slide, 0.9, 1.7, 0.09, 2.2, MINT)
    _text(slide, 1.3, 1.62, 10.5, 0.4, t["s14_kicker"], size=12, bold=True, color=MINT)
    _text(slide, 1.28, 2.05, 10.6, 1.9, t["s14_title"], size=32, bold=True, color=WHITE,
          spacing=1.2)
    _text(slide, 1.3, 4.55, 11.0, 1.6,
          "github.com/ilkerhalil/agent-registry\n"
          "github.com/ilkerhalil/agent-registry-sdk\n"
          "github.com/ilkerhalil/agent-runner\n"
          "github.com/ilkerhalil/evalkit",
          size=13, mono=True, color=MINT, spacing=1.35)
    _text(slide, 1.3, 6.55, 11.0, 0.4, t["s14_meta"], size=14, color=MUTED)

    OUT.mkdir(exist_ok=True)
    target = OUT / f"agentic-governance-{lang}.pptx"
    prs.save(target)
    return target


if __name__ == "__main__":
    wanted = sys.argv[1:] or ["tr", "en"]
    for lang_code in wanted:
        print(build(lang_code))

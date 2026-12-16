"""Собирает отчёт (DOCX) и страницу для показа (HTML) из готовых схем в img/."""
import pathlib
import sys
from html import escape

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from content import TITLE, SUBTITLE, INTRO, SECTIONS, WHY_TITLE, WHY  # noqa: E402

from docx import Document  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402

ROOT = pathlib.Path(__file__).parent.parent
IMG = ROOT / "img"
RED = RGBColor(0xC1, 0x27, 0x2D)


def build_docx():
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2)
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    for name in ("Heading 1", "Heading 2"):
        doc.styles[name].font.name = "Times New Roman"
        doc.styles[name].font.color.rgb = RED

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(TITLE)
    r.bold = True
    r.font.size = Pt(16)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(SUBTITLE)
    r.italic = True
    p = doc.add_paragraph("Выполнил: Мамадорифов Таки")
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    for t in INTRO:
        doc.add_paragraph(t)

    width = sec.page_width - sec.left_margin - sec.right_margin
    for n, s in enumerate(SECTIONS, 1):
        doc.add_heading(s["title"], level=2).paragraph_format.keep_with_next = True
        doc.add_paragraph(s["lead"]).paragraph_format.keep_with_next = True
        pic = doc.add_paragraph()
        pic.paragraph_format.keep_with_next = True
        pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic.add_run().add_picture(str(IMG / f"{s['img']}.png"), width=width)
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rc = cap.add_run(f"Рисунок {n} — {s['title'].split('. ', 1)[1]}")
        rc.italic = True
        rc.font.size = Pt(10)
        for pt in s["points"]:
            doc.add_paragraph(pt, style="List Bullet")

    doc.add_heading(WHY_TITLE, level=2)
    for head, body in WHY:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(head + ": ").bold = True
        p.add_run(body)

    out = ROOT / "BPMN_Лаб_8_часть_1.docx"
    doc.save(out)
    return out


def build_html():
    parts = []
    for s in SECTIONS:
        svg = (IMG / f"{s['img']}.svg").read_text(encoding="utf-8")
        svg = svg.replace("<svg ", '<svg style="width:100%;height:auto" ', 1)
        # у каждого SVG свои id маркеров, чтобы схемы не мешали друг другу на одной странице
        for mid in ("seqArrow", "msgArrow", "msgStart"):
            svg = svg.replace(f'id="{mid}"', f'id="{mid}-{s["img"]}"').replace(
                f"url(#{mid})", f"url(#{mid}-{s['img']})")
        pts = "".join(f"<li>{escape(x)}</li>" for x in s["points"])
        parts.append(
            f'<section><h2>{escape(s["title"])}</h2><p class="lead">{escape(s["lead"])}</p>'
            f'<figure>{svg}</figure><ul>{pts}</ul></section>')
    why = "".join(f"<li><b>{escape(h)}:</b> {escape(b)}</li>" for h, b in WHY)
    intro = "".join(f"<p>{escape(t)}</p>" for t in INTRO)
    html = f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(TITLE)}</title>
<style>
body{{margin:0;background:#f6f4f1;color:#1f1f1f;font:17px/1.6 Arial,Helvetica,sans-serif}}
header{{background:#080808;color:#F0EDE8;padding:2.5rem 1.5rem;text-align:center}}
header h1{{margin:0 0 .4rem;font-size:2rem}} header p{{margin:0;color:#E8353C}}
main{{max-width:1000px;margin:0 auto;padding:1.5rem}}
section{{background:#fff;border-radius:12px;padding:1.5rem 1.8rem;margin:1.5rem 0;box-shadow:0 1px 4px rgba(0,0,0,.08)}}
h2{{color:#C1272D;margin-top:0}} .lead{{font-size:1.05rem}}
figure{{margin:1rem 0;overflow-x:auto}} li{{margin:.35rem 0}}
</style></head><body>
<header><h1>{escape(TITLE)}</h1><p>{escape(SUBTITLE)}</p><p style="color:#F0EDE8;margin-top:.6rem">Выполнил: Мамадорифов Таки</p></header>
<main><section>{intro}</section>
{''.join(parts)}
<section><h2>{escape(WHY_TITLE)}</h2><ul>{why}</ul></section></main>
</body></html>
"""
    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8")
    return out


if __name__ == "__main__":
    print(build_docx())
    print(build_html())

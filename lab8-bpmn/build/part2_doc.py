"""Отчёт по части 2 (вариант 18): DOCX + HTML-страница."""
import pathlib
from html import escape

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

ROOT = pathlib.Path(__file__).parent.parent
RED = RGBColor(0xC1, 0x27, 0x2D)

TITLE = "Лабораторная работа №8. BPMN — часть 2"
VARIANT = ("Вариант 18. Организация корпоративного мероприятия агентством "
           "(утверждение бюджета, параллельное бронирование площадки и поиск ведущего, "
           "выбор опций: кейтеринг/фотограф/трансфер для гостей).")
AUTHOR = "Выполнил: Мамадорифов Таки"

PARTICIPANTS = [
    ("Клиент (компания-заказчик)", "внешний участник; показан свёрнутым пулом, с агентством общается только сообщениями: заявка, смета, решение по бюджету и выбор опций, счёт."),
    ("Event-агентство → дорожка «Менеджер проекта»", "ведёт клиента: собирает требования, готовит и корректирует смету, проводит мероприятие."),
    ("Event-агентство → дорожка «Координатор»", "работает с подрядчиками: площадка, ведущий, кейтеринг, фотограф, трансфер."),
]

STEPS = [
    "Процесс запускается, когда от клиента приходит заявка на корпоратив (начальное событие-сообщение).",
    "Менеджер собирает требования (дата, число гостей, формат), составляет смету и отправляет её клиенту.",
    "Агентство ждёт ответа клиента (промежуточное событие-сообщение).",
    "XOR «Бюджет утверждён?»: если нет — менеджер корректирует смету и снова отправляет её клиенту (цикл; возврат сходится с основным потоком через XOR-слияние перед отправкой сметы); если да — процесс идёт дальше.",
    "AND: координатор одновременно бронирует площадку и ищет ведущего. Сходящий параллельный шлюз ждёт, пока будут выполнены обе задачи.",
    "OR «Какие опции выбрал клиент?»: запускаются только выбранные ветви — кейтеринг, фотограф, трансфер гостей (одна, две или все три). Если клиент не выбрал ни одной опции, срабатывает поток по умолчанию (косая черта) прямо к сходящему шлюзу. Сходящий инклюзивный шлюз ждёт все запущенные ветви.",
    "Менеджер проводит мероприятие (свёрнутый подпроцесс), после чего клиенту выставляется итоговый счёт (конечное событие-сообщение).",
]

GATEWAYS = [
    ("Эксклюзивный (XOR, «×»)", "Бюджет утверждён?",
     "Ровно один исход: смета утверждена или уходит на доработку."),
    ("Параллельный (AND, «+»)", "Бронирование площадки + поиск ведущего",
     "Работы независимы и идут одновременно; дальше — только когда готовы обе."),
    ("Инклюзивный (OR, «○»)", "Кейтеринг / фотограф / трансфер",
     "Выполняются только выбранные опции; если ни одной — поток по умолчанию."),
]


def build_docx():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(11.5)
    st.paragraph_format.space_after = Pt(2)
    for name in ("Heading 1", "Heading 2"):
        doc.styles[name].font.name = "Times New Roman"
        doc.styles[name].font.color.rgb = RED
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2)
    sec.top_margin = sec.bottom_margin = Cm(1.8)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(TITLE); r.bold = True; r.font.size = Pt(16)
    p = doc.add_paragraph(AUTHOR); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    doc.add_paragraph().add_run("Задание: ").bold = True
    doc.paragraphs[-1].add_run("создать BPMN-схему бизнес-процесса, используя три вида шлюзов. " + VARIANT)

    doc.add_heading("1. Участники процесса", level=2)
    for h, b in PARTICIPANTS:
        p = doc.add_paragraph(style="List Bullet"); p.add_run(h + " — ").bold = True; p.add_run(b)

    doc.add_heading("2. Описание процесса", level=2)
    for s in STEPS:
        doc.add_paragraph(s, style="List Number")

    doc.add_heading("3. Использованные шлюзы", level=2)
    t = doc.add_table(rows=1, cols=3); t.style = "Table Grid"
    for c, txt in zip(t.rows[0].cells, ("Шлюз", "Где в процессе", "Почему именно он")):
        c.text = ""; c.paragraphs[0].add_run(txt).bold = True
    for row in GATEWAYS:
        cells = t.add_row().cells
        for c, txt in zip(cells, row):
            c.text = txt

    # альбомная страница под схему
    land = doc.add_section()
    land.orientation = WD_ORIENT.LANDSCAPE
    land.page_width, land.page_height = sec.page_height, sec.page_width
    land.left_margin = land.right_margin = Cm(1.2)
    land.top_margin = land.bottom_margin = Cm(1.2)
    doc.add_heading("4. BPMN-схема процесса", level=2)
    pic = doc.add_paragraph(); pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic.add_run().add_picture(str(ROOT / "img" / "07_variant18.png"),
                              width=land.page_width - land.left_margin - land.right_margin)
    cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rc = cap.add_run("Рисунок 1 — Организация корпоративного мероприятия агентством (BPMN 2.0)")
    rc.italic = True; rc.font.size = Pt(10)
    p = doc.add_paragraph()
    p.add_run("Обозначения: ").bold = True
    p.add_run("○ тонкий — начальное событие, ◎ двойной — промежуточное, ● толстый — конечное; "
              "значок письма — событие-сообщение; человек на задаче — задача сотрудника, конверт — отправка "
              "сообщения, [+] — свёрнутый подпроцесс; косая черта на стрелке — поток по умолчанию; сплошная стрелка — поток управления, пунктир с кружком — "
              "поток сообщений, точечная линия — ассоциация с аннотацией.")
    out = ROOT / "BPMN_Лаб_8_часть_2_вариант_18.docx"
    doc.save(out)
    return out


def build_html():
    svg = (ROOT / "img" / "07_variant18.svg").read_text(encoding="utf-8")
    svg = svg.replace("<svg ", '<svg style="width:100%;height:auto" ', 1)
    parts = "".join(f"<li><b>{escape(h)}</b> — {escape(b)}</li>" for h, b in PARTICIPANTS)
    steps = "".join(f"<li>{escape(s)}</li>" for s in STEPS)
    rows = "".join("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in r) + "</tr>" for r in GATEWAYS)
    html = f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(TITLE)}</title>
<style>
body{{margin:0;background:#f6f4f1;color:#1f1f1f;font:17px/1.6 Arial,Helvetica,sans-serif}}
header{{background:#080808;color:#F0EDE8;padding:2.2rem 1.5rem;text-align:center}}
header h1{{margin:0 0 .4rem;font-size:2rem}} header p{{margin:.2rem 0;color:#E8353C}}
main{{max-width:1300px;margin:0 auto;padding:1.5rem}}
section{{background:#fff;border-radius:12px;padding:1.5rem 1.8rem;margin:1.5rem 0;box-shadow:0 1px 4px rgba(0,0,0,.08)}}
h2{{color:#C1272D;margin-top:0}} figure{{margin:0;overflow-x:auto}} li{{margin:.35rem 0}}
table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #ccc;padding:.5rem .7rem;text-align:left;vertical-align:top}}
th{{background:#faf3e8}}
</style></head><body>
<header><h1>{escape(TITLE)}</h1><p>{escape(VARIANT)}</p><p style="color:#F0EDE8">{escape(AUTHOR)}</p></header>
<main>
<section><h2>BPMN-схема процесса</h2><figure>{svg}</figure></section>
<section><h2>Участники</h2><ul>{parts}</ul></section>
<section><h2>Ход процесса</h2><ol>{steps}</ol></section>
<section><h2>Три вида шлюзов</h2><table><tr><th>Шлюз</th><th>Где в процессе</th><th>Почему именно он</th></tr>{rows}</table></section>
</main></body></html>
"""
    out = ROOT / "part2.html"
    out.write_text(html, encoding="utf-8")
    return out


if __name__ == "__main__":
    print(build_docx())
    print(build_html())

"""Часть 2, вариант 18: организация корпоративного мероприятия агентством.

Одна модель -> две выдачи: SVG-картинка (через bpmn_svg) и файл .bpmn (BPMN 2.0 XML с диаграммой),
который открывается в bpmn.io, Camunda Modeler и т. п.
"""
import pathlib
import sys
from xml.sax.saxutils import escape, quoteattr

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from bpmn_svg import Diagram  # noqa: E402

ROOT = pathlib.Path(__file__).parent.parent
W, H = 1770, 640

# ---------------------------------------------------------------- участники
CLIENT = dict(id="Participant_Client", name="Клиент (компания-заказчик)", x=20, y=20, w=1730, h=60)
AGENCY = dict(id="Participant_Agency", name="Event-агентство", x=20, y=140, w=1730, h=470)
LANES = [
    dict(id="Lane_Manager", name="Менеджер проекта", y=140, h=190),
    dict(id="Lane_Coord", name="Координатор", y=330, h=280),
]

# ---------------------------------------------------------------- узлы
# type, lane, центр (cx, cy) для событий/шлюзов или (x, y, w, h) для задач, подпись
N = {}


def ev(i, t, lane, cx, cy, name=""):
    N[i] = dict(type=t, lane=lane, x=cx - 20, y=cy - 20, w=40, h=40, cx=cx, cy=cy, name=name)


def gw(i, t, lane, cx, cy, name=""):
    N[i] = dict(type=t, lane=lane, x=cx - 25, y=cy - 25, w=50, h=50, cx=cx, cy=cy, name=name)


def tk(i, t, lane, x, cy, w, h, name, marker=None):
    N[i] = dict(type=t, lane=lane, x=x, y=cy - h // 2, w=w, h=h, cx=x + w / 2, cy=cy, name=name, marker=marker)


M, C = "Lane_Manager", "Lane_Coord"
ev("Start", "startMsg", M, 115, 250, "Заявка на корпоратив")
tk("T_Req", "user", M, 145, 250, 120, 70, "Собрать требования")
tk("T_Est", "user", M, 290, 250, 120, 70, "Составить смету")
gw("G_Merge", "xor", M, 465, 250)
tk("T_Send", "send", M, 525, 250, 120, 70, "Отправить смету клиенту")
ev("E_Answer", "catchMsg", M, 695, 250, "Ответ клиента")
gw("G_Budget", "xor", M, 770, 250, "Бюджет утверждён?")
tk("T_Fix", "user", M, 730, 175, 150, 50, "Скорректировать смету")
gw("G_AndSplit", "and", C, 860, 465)
tk("T_Venue", "user", C, 920, 420, 140, 60, "Забронировать площадку")
tk("T_Host", "user", C, 920, 535, 140, 60, "Найти ведущего")
gw("G_AndJoin", "and", C, 1110, 465)
gw("G_OrSplit", "or", C, 1190, 465, "Какие опции выбрал клиент?")
tk("T_Food", "user", C, 1290, 385, 150, 56, "Заказать кейтеринг")
tk("T_Photo", "user", C, 1290, 465, 150, 56, "Договориться с фотографом")
tk("T_Bus", "user", C, 1290, 545, 150, 56, "Организовать трансфер гостей")
gw("G_OrJoin", "or", C, 1490, 465)
tk("T_Event", "sub", M, 1490, 250, 130, 70, "Провести мероприятие", marker="sub")
ev("End", "endMsg", M, 1670, 250, "Счёт выставлен")

# подписи шлюзов: (x, y, w, h) — первая строка текста начинается в (x, y+8)
GW_LABELS = {"G_Budget": (780, 280, 75, 32, ["Бюджет", "утверждён?"]),
             "G_OrSplit": (1197, 402, 90, 32, ["Какие опции", "выбрал клиент?"])}

# ---------------------------------------------------------------- потоки управления
F = []


def fl(src, tgt, pts, name=None, label_at=None, default=False):
    F.append(dict(id=f"Flow_{len(F) + 1}", src=src, tgt=tgt, pts=pts, name=name, label_at=label_at, default=default))


fl("Start", "T_Req", [(135, 250), (145, 250)])
fl("T_Req", "T_Est", [(265, 250), (290, 250)])
fl("T_Est", "G_Merge", [(410, 250), (440, 250)])
fl("G_Merge", "T_Send", [(490, 250), (525, 250)])
fl("T_Send", "E_Answer", [(645, 250), (675, 250)])
fl("E_Answer", "G_Budget", [(715, 250), (745, 250)])
fl("G_Budget", "T_Fix", [(770, 225), (770, 200)], "Нет", (778, 213))
fl("T_Fix", "G_Merge", [(730, 175), (465, 175), (465, 225)])
fl("G_Budget", "G_AndSplit", [(795, 250), (860, 250), (860, 440)], "Да", (812, 240))
fl("G_AndSplit", "T_Venue", [(885, 465), (900, 465), (900, 420), (920, 420)])
fl("G_AndSplit", "T_Host", [(860, 490), (860, 535), (920, 535)])
fl("T_Venue", "G_AndJoin", [(1060, 420), (1110, 420), (1110, 440)])
fl("T_Host", "G_AndJoin", [(1060, 535), (1110, 535), (1110, 490)])
fl("G_AndJoin", "G_OrSplit", [(1135, 465), (1165, 465)])
fl("G_OrSplit", "T_Food", [(1190, 440), (1190, 385), (1290, 385)], "кейтеринг", (1196, 374))
fl("G_OrSplit", "T_Photo", [(1215, 465), (1290, 465)], "фотограф", (1220, 454))
fl("G_OrSplit", "T_Bus", [(1190, 490), (1190, 545), (1290, 545)], "трансфер", (1196, 534))
fl("G_OrSplit", "G_OrJoin", [(1190, 490), (1190, 590), (1490, 590), (1490, 490)],
   "без доп. опций (по умолчанию)", (1260, 580), default=True)
fl("T_Food", "G_OrJoin", [(1440, 385), (1490, 385), (1490, 440)])
fl("T_Photo", "G_OrJoin", [(1440, 465), (1465, 465)])
fl("T_Bus", "G_OrJoin", [(1440, 545), (1490, 545), (1490, 490)])
fl("G_OrJoin", "T_Event", [(1515, 465), (1555, 465), (1555, 285)])
fl("T_Event", "End", [(1620, 250), (1650, 250)])

# ---------------------------------------------------------------- потоки сообщений
MSG = [
    dict(id="Msg_Request", name="заявка", src=CLIENT["id"], tgt="Start", pts=[(115, 80), (115, 230)], label_at=(123, 110)),
    dict(id="Msg_Estimate", name="смета", src="T_Send", tgt=CLIENT["id"], pts=[(560, 215), (560, 80)], label_at=(568, 110)),
    dict(id="Msg_Answer", name="решение по бюджету и выбор опций", src=CLIENT["id"], tgt="E_Answer",
         pts=[(695, 80), (695, 230)], label_at=(703, 110)),
    dict(id="Msg_Invoice", name="счёт", src="End", tgt=CLIENT["id"], pts=[(1670, 230), (1670, 80)], label_at=(1630, 110)),
]

# ---------------------------------------------------------------- аннотации
ANN = [
    dict(id="Ann_Loop", text="Смета дорабатывается, пока клиент не утвердит бюджет",
         x=920, y=150, w=200, h=56, link="G_Budget", pts=[(920, 195), (788, 240)]),
    dict(id="Ann_Or", text="Можно выбрать одну, две или все три опции; если ничего не выбрано — путь по умолчанию",
         x=1170, y=150, w=260, h=64, link="G_OrSplit", pts=[(1180, 214), (1186, 443)]),
]


# ================================================================= SVG
def build_svg():
    d = Diagram(W, H)
    d.raw(f'<rect x="{CLIENT["x"]}" y="{CLIENT["y"]}" width="{CLIENT["w"]}" height="{CLIENT["h"]}" '
          f'fill="#f4f4f4" stroke="#1f1f1f" stroke-width="2"/>')
    d.text(CLIENT["x"] + CLIENT["w"] / 2, CLIENT["y"] + CLIENT["h"] / 2, CLIENT["name"], size=15, weight="bold")
    d.pool(AGENCY["x"], AGENCY["y"], AGENCY["w"], AGENCY["h"], AGENCY["name"],
           [(ln["name"], ln["h"]) for ln in LANES])
    for a in ANN:
        d.annotation(a["x"], a["y"], a["w"], a["h"], a["text"])
        d.assoc(a["pts"])
    for f in F:
        d.seq(f["pts"], f["name"], f["label_at"], default=f["default"])
    for m in MSG:
        d.msg(m["pts"], m["name"], m["label_at"])
    kinds = {"user": "user", "send": "send", "sub": None}
    for i, n in N.items():
        t = n["type"]
        if t == "startMsg":
            d.event(n["cx"], n["cy"], "start", "message", n["name"])
        elif t == "catchMsg":
            d.event(n["cx"], n["cy"], "inter", "message", n["name"])
        elif t == "endMsg":
            d.event(n["cx"], n["cy"], "end", "message", n["name"])
        elif t in ("xor", "and", "or"):
            d.gateway(n["cx"], n["cy"], {"xor": "x", "and": "+", "or": "o"}[t], s=25)
        else:
            d.task(n["x"], n["y"], n["name"], w=n["w"], h=n["h"], kind=kinds[t], marker=n.get("marker"))
    # подписи шлюзов
    for x, y, w, h, lines in GW_LABELS.values():
        for k, ln in enumerate(lines):
            d.text(x, y + 8 + 15 * k, ln, size=12, anchor="start")
    return d


# ================================================================= BPMN XML
TAG = {"startMsg": "startEvent", "catchMsg": "intermediateCatchEvent", "endMsg": "endEvent",
       "xor": "exclusiveGateway", "and": "parallelGateway", "or": "inclusiveGateway",
       "user": "userTask", "send": "sendTask", "sub": "subProcess"}


def build_bpmn():
    inc = {i: [] for i in N}
    out = {i: [] for i in N}
    for f in F:
        out[f["src"]].append(f["id"])
        inc[f["tgt"]].append(f["id"])
    proc = []
    for i, n in N.items():
        tag = TAG[n["type"]]
        body = "".join(f"<bpmn:incoming>{x}</bpmn:incoming>" for x in inc[i])
        body += "".join(f"<bpmn:outgoing>{x}</bpmn:outgoing>" for x in out[i])
        if n["type"] in ("startMsg", "catchMsg", "endMsg"):
            body += f'<bpmn:messageEventDefinition id="Def_{i}"/>'
        dflt = "".join(f' default="{f["id"]}"' for f in F if f["src"] == i and f["default"])
        proc.append(f'    <bpmn:{tag} id="{i}" name={quoteattr(n["name"])}{dflt}>{body}</bpmn:{tag}>')
    for f in F:
        nm = f' name={quoteattr(f["name"])}' if f["name"] else ""
        proc.append(f'    <bpmn:sequenceFlow id="{f["id"]}"{nm} sourceRef="{f["src"]}" targetRef="{f["tgt"]}"/>')
    for a in ANN:
        proc.append(f'    <bpmn:textAnnotation id="{a["id"]}"><bpmn:text>{escape(a["text"])}</bpmn:text></bpmn:textAnnotation>')
        proc.append(f'    <bpmn:association id="Assoc_{a["id"]}" sourceRef="{a["link"]}" targetRef="{a["id"]}"/>')
    lanes = []
    for ln in LANES:
        refs = "".join(f"<bpmn:flowNodeRef>{i}</bpmn:flowNodeRef>" for i, n in N.items() if n["lane"] == ln["id"])
        lanes.append(f'      <bpmn:lane id="{ln["id"]}" name={quoteattr(ln["name"])}>{refs}</bpmn:lane>')

    def bounds(x, y, w, h):
        return f'<dc:Bounds x="{x}" y="{y}" width="{w}" height="{h}"/>'

    def wps(pts):
        return "".join(f'<di:waypoint x="{x}" y="{y}"/>' for x, y in pts)

    di = [f'      <bpmndi:BPMNShape id="{CLIENT["id"]}_di" bpmnElement="{CLIENT["id"]}" isHorizontal="true">'
          f'{bounds(CLIENT["x"], CLIENT["y"], CLIENT["w"], CLIENT["h"])}</bpmndi:BPMNShape>',
          f'      <bpmndi:BPMNShape id="{AGENCY["id"]}_di" bpmnElement="{AGENCY["id"]}" isHorizontal="true">'
          f'{bounds(AGENCY["x"], AGENCY["y"], AGENCY["w"], AGENCY["h"])}</bpmndi:BPMNShape>']
    for ln in LANES:
        di.append(f'      <bpmndi:BPMNShape id="{ln["id"]}_di" bpmnElement="{ln["id"]}" isHorizontal="true">'
                  f'{bounds(AGENCY["x"] + 30, ln["y"], AGENCY["w"] - 30, ln["h"])}</bpmndi:BPMNShape>')
    for i, n in N.items():
        exp = ' isExpanded="false"' if n["type"] == "sub" else ""
        lab = ""
        if i in GW_LABELS:
            lx, ly, lw, lh, _ = GW_LABELS[i]
            lab = f"<bpmndi:BPMNLabel>{bounds(lx, ly, lw, lh)}</bpmndi:BPMNLabel>"
        di.append(f'      <bpmndi:BPMNShape id="{i}_di" bpmnElement="{i}"{exp}>'
                  f'{bounds(n["x"], n["y"], n["w"], n["h"])}{lab}</bpmndi:BPMNShape>')
    for a in ANN:
        di.append(f'      <bpmndi:BPMNShape id="{a["id"]}_di" bpmnElement="{a["id"]}">'
                  f'{bounds(a["x"], a["y"], a["w"], a["h"])}</bpmndi:BPMNShape>')
        di.append(f'      <bpmndi:BPMNEdge id="Assoc_{a["id"]}_di" bpmnElement="Assoc_{a["id"]}">'
                  f'{wps(list(reversed(a["pts"])))}</bpmndi:BPMNEdge>')
    for f in F + MSG:
        lab = ""
        if f.get("name") and f.get("label_at"):
            lx, ly = f["label_at"]
            lab = f"<bpmndi:BPMNLabel>{bounds(lx, ly - 8, len(f['name']) * 7 + 4, 16)}</bpmndi:BPMNLabel>"
        di.append(f'      <bpmndi:BPMNEdge id="{f["id"]}_di" bpmnElement="{f["id"]}">{wps(f["pts"])}{lab}</bpmndi:BPMNEdge>')

    msgs = "\n".join(
        f'    <bpmn:messageFlow id="{m["id"]}" name={quoteattr(m["name"])} sourceRef="{m["src"]}" targetRef="{m["tgt"]}"/>'
        for m in MSG)
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL"
  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"
  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"
  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"
  id="Definitions_Var18" targetNamespace="http://bpmn.io/schema/bpmn">
  <bpmn:collaboration id="Collaboration_Var18">
    <bpmn:participant id="{CLIENT["id"]}" name={quoteattr(CLIENT["name"])}/>
    <bpmn:participant id="{AGENCY["id"]}" name={quoteattr(AGENCY["name"])} processRef="Process_Agency"/>
{msgs}
  </bpmn:collaboration>
  <bpmn:process id="Process_Agency" name="Организация корпоративного мероприятия" isExecutable="false">
    <bpmn:laneSet id="LaneSet_Agency">
{chr(10).join(lanes)}
    </bpmn:laneSet>
{chr(10).join(proc)}
  </bpmn:process>
  <bpmndi:BPMNDiagram id="Diagram_Var18">
    <bpmndi:BPMNPlane id="Plane_Var18" bpmnElement="Collaboration_Var18">
{chr(10).join(di)}
    </bpmndi:BPMNPlane>
  </bpmndi:BPMNDiagram>
</bpmn:definitions>
'''
    return xml


if __name__ == "__main__":
    img = ROOT / "img"
    d = build_svg()
    (img / "07_variant18.svg").write_text(d.svg(), encoding="utf-8")
    (ROOT / "variant18_corporate_event.bpmn").write_text(build_bpmn(), encoding="utf-8")
    import json
    sizes = pathlib.Path(__file__).parent / "sizes.json"
    meta = [m for m in json.loads(sizes.read_text()) if m["name"] != "07_variant18"] if sizes.exists() else []
    meta.append({"name": "07_variant18", "w": W, "h": H})
    sizes.write_text(json.dumps(meta))
    print("ok")

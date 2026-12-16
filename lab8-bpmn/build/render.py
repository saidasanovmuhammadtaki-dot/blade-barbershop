import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from diagrams import FIGS
out = pathlib.Path(__file__).parent.parent / "img"
out.mkdir(exist_ok=True)
meta = []
for name, fn in FIGS.items():
    d = fn()
    (out / f"{name}.svg").write_text(d.svg(), encoding="utf-8")
    meta.append({"name": name, "w": d.w, "h": d.h})
(pathlib.Path(__file__).parent / "sizes.json").write_text(json.dumps(meta))

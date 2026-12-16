# Лабораторная работа №8 — BPMN, часть 1

Примеры элементов BPMN 2.0 на процессах барбершопа BLADE.

- `BPMN_Лаб_8_часть_1.docx` — отчёт для сдачи (схемы + пояснения).
- `index.html` — та же работа в виде страницы для показа на лекции.
- `img/` — схемы в SVG и PNG.
- `build/` — исходники: схемы описаны кодом, отчёт собирается заново.

Пересборка:

```sh
python3 build/render.py      # схемы -> img/*.svg
node build/png.js            # img/*.svg -> img/*.png (Playwright)
python3 build/build_docs.py  # отчёт .docx и index.html
```

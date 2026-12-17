# Лабораторная работа №8 — BPMN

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

## Часть 2 — вариант 18 (корпоративное мероприятие)

- `BPMN_Лаб_8_часть_2_вариант_18.docx` — отчёт (описание, таблица шлюзов, схема на альбомной странице).
- `part2.html` — страница с схемой.
- `variant18_corporate_event.bpmn` — та же схема в формате BPMN 2.0: открывается в https://demo.bpmn.io или Camunda Modeler.
- Пересборка: `python3 build/part2.py && node build/png.js && python3 build/part2_doc.py`.

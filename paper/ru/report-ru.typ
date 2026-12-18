// Russian submission skeleton (Phase C) — translate draft-v1.md into this file
// only after numbers freeze (see paper/lessons-and-latex-workflow.md, dual-language workflow).
// Interim English reading PDF is built from draft-v1.md via pandoc+typst (paper/build/);
// this file is the submission artifact template: title page, styles, structure.
#set page(
  paper: "a4",
  margin: (left: 25mm, right: 15mm, top: 20mm, bottom: 20mm),
  numbering: none, // title page unnumbered; numbering switched on after it (spec §4)
)
#set text(
  font: ("PT Serif", "Times New Roman", "Liberation Serif"),
  size: 11pt,
  lang: "ru",
)
#set par(justify: true, leading: 1.25em, spacing: 0.65em) // spacing chosen over first-line indent (spec: pick one)
#set heading(numbering: none)
#show heading.where(level: 1): it => block(above: 1.2em, below: 0.8em)[#text(size: 13pt, weight: "bold")[#it.body]]
#show heading.where(level: 2): it => block(above: 1em, below: 0.6em)[#text(weight: "bold")[#it.body]]

// ---- Титульный лист (exact layout block of Шаблон_Титул отчёта по практике.docx) ----
// Confirm supervisor exact title/degree before final render (spec §1).
#align(center)[
  Санкт-Петербургский государственный университет \
  Искусственный интеллект и наука о данных
]
#v(3.5cm)
#align(center)[
  Савков Дмитрий Вадимович \
  #v(1.2cm)
  Тема практики \
  Отчёт о прохождении \
  Учебной (ознакомительной) практики
]
#v(4cm)
Научный руководитель: \
ст. преподаватель кафедры информатики Ю. А. Андреев
#v(2.5cm)
#align(center)[Санкт-Петербург \
2026]
#pagebreak()
#set page(numbering: "1")

#outline(title: "Содержание", depth: 2)
#pagebreak()

// ---- Structure per spec §4 (Phase C: translate section by section) ----
= Введение
// TODO(Phase C): problem, scope, error-budget thesis, 4 tasks, roadmap. Numbers from data/numbers.json only.

= Постановка задачи и краткий обзор литературы
// TODO(Phase C): 4 thematic paragraphs + 3-sentence gap. Citations numeric GOST [1] (see refs.bib).

= Методология и экспериментальные контроли
// TODO(Phase C): 3-tier splits (TVD 0.026 + reuse disclosure), models (secondary-historical),
// judge protocol (answer-only + abstention rule + human paired-flip check), no-context control (0/52),
// clustered bootstrap & noise floors, Таблица 1.

= Результаты и абляции
== 6.1 Декомпозиция бюджета ошибок: поиск vs. чтение
== 6.2 Порядок и дистракторы
== 6.3 Рычаги читателя: перечисление, CoT, reasoning и безопасность отказов
== 6.4 Сравнение по стоимости и точности: извлечение и агенты
== 6.5 Отрицательные результаты и факторы в пределах шума

= Анализ ошибок и разбор примеров

= Обсуждение, практические рекомендации и ограничения

= Заключение

= Список литературы
// TODO(Phase C): GOST numeric bibliography (style gost-r-7-0-5-2008-numeric, IEEE numeric fallback)
// generated from paper/refs.bib via pandoc --citeproc --csl=<gost-style> or typst bibliography().

= Приложения
== Приложение А. Соответствие обозначений (Paper Name → Repo ID)
== Приложение Б. Промпты читателя и шаблоны судьи
== Приложение В. Реестр запусков (910 runs) и раскрытие бага пак-билдера
== Приложение Г. Детали пилотной выборки
== Приложение Д. Стоимость по скоупам
== Приложение Е. Воспроизводимость и раскрытие использования ИИ

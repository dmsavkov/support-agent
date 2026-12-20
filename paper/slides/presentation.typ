// Defense deck v2 — SLIDES-SPEC archetypes (paper/docs/SLIDES-SPEC.md), Typst 254x142.9mm.
// Numbers from paper/data/numbers.json via scripts/make_slide_figures.py (RU slide figures).
#let crimson = rgb("#9F2D20")
#let steel = rgb("#2B5C8F")
#let amber = rgb("#D97706")
#let mutedred = rgb("#B91C1C")
#let charcoal = rgb("#1F2937")
#let gray = rgb("#6B7280")
#let cardbg = rgb("#F4F5F7")
#let altrow = rgb("#F9FAFB")

#set page(
  width: 254mm, height: 142.9mm,
  margin: (left: 16mm, right: 16mm, top: 10mm, bottom: 11mm),
  numbering: none,
  footer: context {
    let n = counter(page).get().first()
    if n == 1 { none } else if n <= 10 {
      grid(columns: (1fr, auto), align: (left, right),
        text(size: 9pt, fill: gray)[Бюджет ошибок LongMemEval — Савков Д. В.],
        text(size: 9pt, fill: gray)[#n / 10])
    } else {
      grid(columns: (1fr, auto), align: (left, right),
        text(size: 9pt, fill: gray)[Бюджет ошибок LongMemEval],
        text(size: 9pt, fill: gray)[A#((n - 10))])
    }
  },
)
#set text(font: ("PT Sans", "Inter", "Fira Sans", "Segoe UI", "Arial"), size: 15pt, lang: "ru", fill: charcoal)
#set par(leading: 1.3em, spacing: 0.7em)
#let head(t) = block(above: 0mm, below: 5mm)[#text(size: 21pt, weight: "bold", fill: charcoal)[#t] \ #v(2mm) \ #line(length: 100%, stroke: 2.5pt + crimson)]
#let card(title, body, accent: crimson, h: auto) = block(height: h, fill: cardbg, stroke: (left: 3pt + accent), inset: 12pt, radius: 3pt)[#text(size: 16pt, weight: "bold")[#title] \ #body]
#let stagebox(t) = block(fill: cardbg, stroke: steel + 0.75pt, inset: 10pt, radius: 4pt, align(center)[*#t*])
#let strip(body) = block(width: 100%, fill: cardbg, stroke: (left: 3pt + crimson), inset: 10pt, radius: 3pt)[#text(size: 13pt)[#body]]

// 1. Титульный слайд (архетип T; логотип: ассет отсутствует в spec-папке — текстовый заголовок)
#align(center)[
  #text(size: 13pt, fill: gray)[Санкт-Петербургский государственный университет \
  Математико-механический факультет, кафедра информатики \
  Искусственный интеллект и наука о данных]
]
#v(1fr)
#align(center)[
  #text(size: 24pt, weight: "bold")[Декомпозиция бюджета ошибок \
  долговременной памяти LLM на LongMemEval]
  #v(4mm)
  #align(center)[#line(length: 35mm, stroke: 3pt + crimson)]
  #v(4mm)
  #text(size: 15pt, fill: gray)[Где на самом деле ломаются длинные диалоги: \
  поиск, представление, чтение или отказ?]
]
#v(1fr)
#grid(
  columns: (1fr, 1fr),
  align: (left, right),
  [Савков Дмитрий Вадимович, группа 25.Б81‑мм],
  [Научный руководитель: ст. преподаватель \
  кафедры информатики Ю. А. Андреев],
)
#v(4mm)
Санкт-Петербург, 2026
#pagebreak()

// 2. Проблема (архетип B: баннер-диаграмма + две карточки)
#head[Итоговая точность скрывает стадию потери баллов]
#grid(
  columns: (1fr, auto, 1fr, auto, 1fr, auto, 1fr),
  align: center + horizon,
  stagebox[Поиск], text(size: 20pt, fill: steel)[→],
  stagebox[Представление], text(size: 20pt, fill: steel)[→],
  stagebox[Чтение], text(size: 20pt, fill: steel)[→],
  stagebox[Отказ],
)
#v(6mm)
#grid(
  columns: (1fr, 1fr),
  gutter: 8mm,
  card([Проблема], [
    - Один итоговый балл не различает стадии.
    - Усилия тратятся не на то звено.
  ], h: 55mm),
  card([Гипотеза], [
    - «Виноват поиск» против «виновато чтение».
    - Проверяем обе на одном конвейере.
  ], accent: steel, h: 55mm),
)

#pagebreak()

// 3. Существующие работы (архетип C: таблица + полоска)
#head[Существующие работы не строят единый бюджет ошибок]
#text(size: 13pt)[
#table(
  columns: (1fr, 1.6fr, 1.3fr, 1.5fr),
  align: (left, left, left, left),
  stroke: (top: 1.2pt + charcoal, bottom: 1.2pt + charcoal, left: none, right: none, x: none, y: none),
  inset: (x: 4mm, y: 3mm),
  table.header(
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Направление*],
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Ключевые работы*],
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Что проверяют*],
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Чего не хватает*],
  ),
  [*Бенчмарки*], [LongMemEval, LoCoMo], [память в диалогах], [нет бюджета по стадиям],
  table.cell(fill: altrow)[*Дистракторы*], table.cell(fill: altrow)[Lost in the Middle, Shi, Cuconasu], table.cell(fill: altrow)[позиция, шум], table.cell(fill: altrow)[нет дозы на наборах],
  [*Промпты и рассуждения*], [CoT, Scratchpad, test-time compute], [промежуточные шаги], [нет парного контроля длины],
  table.cell(fill: altrow)[*Агенты и память*], table.cell(fill: altrow)[MemGPT, MemoryBank], table.cell(fill: altrow)[навигация, запись], table.cell(fill: altrow)[нет разбора после открытия],
)]
#v(5mm)
#strip([*Открытая проблема:* нет поэтапного бюджета на парных контрольных условиях.])

#pagebreak()

// 4. Цель и задачи (архетип B: баннер + сетка 2x2)
#head[Цель — бюджет ошибок по стадиям на LongMemEval]
#card([Цель], [Бюджет ошибок по стадиям при парных контролях.])
#v(3mm)
#grid(
  columns: (1fr, 1fr),
  gutter: 4mm,
  align: top,
  card([1. Протокол], [Выборки, наборы сессий, судья, шум.]),
  card([2. Поиск и порядок], [Полнота, пересортировка, дистракторы.], accent: steel),
  card([3. Методы чтения и отказы], [Перечисление, рассуждения, отказы.], accent: steel),
  card([4. Извлечение и агенты], [Стоимость и точность методов.]),
)

#pagebreak()

// 5. Протокол (архетип B: две карточки)
#head[Протокол: четыре выборки и парные контроли]
#grid(
  columns: (1fr, 1fr),
  gutter: 8mm,
  card([Выборки], [
    - Разработка: n=61 (длинные истории).
    - Пилот: n=40 (короткие).
    - Контроль: n=70, TVD 0,026 (многократна — раскрыто).
    - Отложенная: n=110 (не открывалась).
  ], h: 88mm),
  card([Контроли], [
    - Истории 38–55 / 460–490; наборы 5/10 (BM25, RRF).
    - Судья видит только финальный ответ.
    - Бутстрэп по вопросам; шум ≤3/35, ≤5/61, ≤3/30.
    - Второй читатель исторический — маршрут закрыт.
  ], accent: steel, h: 88mm),
)

#pagebreak()

// 6. Поиск vs чтение (архетип A: график + полоска)
#head[Ошибки чтения доминируют лишь на коротких историях]
#align(center)[#image("figures/fig1_slide.pdf", width: 100%)]
#v(4mm)
#strip([
  Короткие: 10/14 ошибок при всех опорных сессиях; длинные: 10/20 и 11/20. \
  Расширение набора: полнота 47→58/61, точность не растёт (37→38→37).
])

#pagebreak()

// 7. Порядок и дистракторы (архетип A)
#head[Пересортировка тех же сессий не повышает точность]
#align(center)[#image("figures/fig2_slide.pdf", width: 68%)]
#v(4mm)
#strip([
  Хронологический порядок: −3,0 и +1,0 — в пределах шума ±5/61. \
  Доза дистракторов: укороченные точки готовы, полная кривая — перезапуск.
])

#pagebreak()

// 8. Рычаги читателя (архетип C: таблица + полоска)
#head[Перечисление и рассуждения помогают, но имеют цену]
#text(size: 13pt)[
#table(
  columns: (1.5fr, 1fr, 1.7fr),
  align: (left, right, left),
  inset: (x: 4mm, y: 3mm),
  stroke: (top: 1.2pt + charcoal, bottom: 1.2pt + charcoal, left: none, right: none, x: none, y: none),
  table.header(
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Метод*],
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Эффект*],
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Цена и ограничения*],
  ),
  [*Структурированное перечисление*], [\+23 [+13, +33] (6×35)], [≈5× токенов; по ячейкам не решающие],
  table.cell(fill: altrow)[*Низкий режим рассуждений*], table.cell(fill: altrow)[31,0 → 38,0 (n=61)], table.cell(fill: altrow)[разработка + 1 свежая ячейка],
  [*Отказы: общее перечисление*], [+4,5 и +3,0 на пуле 26], [оба листинга небезопасны (пул 26)],
  table.cell(fill: altrow)[*Краткое пошаговое рассуждение*], table.cell(fill: altrow)[32,5 (−2,5 к прямому)], table.cell(fill: altrow)[45,9 / 159,9 токенов (длина не выровнена)],
)]
#v(5mm)
#strip([*Бюджет оправдан* в перечислении и рассуждениях при контроле отказов.])

#pagebreak()

// 9. Стоимость vs точность (архетип A: график n=30 + сноска + полоска)
#head[Многошаговые методы уступают одному проходу]
#align(center)[#image("figures/fig3_slide.pdf", width: 68%)]
#text(size: 10pt, fill: gray)[\* Другая метрика затрат: извлечение — только вызовы извлечения; агенты — шаги на вопрос.]
#v(3mm)
#strip([
  Извлечение 19–20/30 при ≈18 вызовах хуже базы 23/30. \
  Агенты 7–9/30; 26/44 ошибок — уже после открытия опорной сессии.
])

#pagebreak()

// 10. Результаты (архетип B: список + нижняя полоса с QR)
#head[Задачи выполнены: ошибка разложена по стадиям]
1. *Построен* протокол: выборки 61/40/70 плюс отложенная 110, судья только по ответу.
2. *Разделены* поиск и чтение: 10/14 против 10/20 и 11/20; пересортировка — ноль.
3. *Оценены* перечисление (+23) и низкий режим рассуждений (31,0→38,0) — цена: токены и отказы.
4. *Сравнены* извлечение и агенты: 19–20/30 и 7–9/30 против перечисления 23/30.
#v(5mm)
#grid(
  columns: (1fr, auto),
  gutter: 8mm,
  align: (left, center),
  [
    *Границы:* бюджетные (free-tier) читатели; синтетические диалоги; LLM-судья без завершённой человеческой проверки. \
    Код и данные: #link("https://github.com/dmsavkov/support-agent")[github.com/dmsavkov/support-agent]
  ],
  image("figures/repo-qr.png", width: 22mm),
)

#pagebreak()

// A1. Судья и контаминация (архетип B: две карточки)
#head[A1. Валидность судьи и контроль утечек]
#grid(
  columns: (1fr, 1fr),
  gutter: 8mm,
  card([Судья], [
    - Оценивает только поле `ANSWER`.
    - Согласие 48/50 (κ=0,92) со слепым LLM-проверяющим.
    - Парные смены ответа размечены: согласие 34/34.
  ], h: 82mm),
  card([Контаминация], [
    - Без контекста: 0/52 верных на отвечаемых.
    - Корректных отказов: 9/9.
    - Заучивания ответов не видно.
  ], accent: steel, h: 82mm),
)

#pagebreak()

// A2. Примеры (архетип C: таблица)
#head[A2. Примеры: подсчёт чинится, агрегация — нет]
#text(size: 13pt)[
#table(
  columns: (1.6fr, 0.8fr, 1.2fr, 1.2fr),
  align: (left, right, right, right),
  inset: (x: 4mm, y: 3mm),
  stroke: (top: 1.2pt + charcoal, bottom: 1.2pt + charcoal, left: none, right: none, x: none, y: none),
  table.header(
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Задача*],
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Эталон*],
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Прямой / агент*],
    table.cell(fill: cardbg, stroke: (bottom: 1pt + charcoal))[*Перечисление*],
  ),
  [Украшения за 2 месяца], [3], [2 (ошибка)], [3 (верно)],
  table.cell(fill: altrow)[Часы игр (сумма)], table.cell(fill: altrow)[140 ч], table.cell(fill: altrow)[175 ч (ошибка)], table.cell(fill: altrow)[135 ч (ошибка)],
  [Растения: агент открыл и процитировал сессию], [8], [«не знаю» (ошибка)], [—],
)]

#pagebreak()

// A3. Статистика (архетип B: две карточки)
#head[A3. Статистический протокол и ограничения]
#grid(
  columns: (1fr, 1fr),
  gutter: 8mm,
  card([Оценка неопределённости], [
    - Кластеризованный по вопросам бутстрэп 90%.
    - Пороги шума: ≤3/35, ≤5/61, ≤3/30.
    - Повторные прогоны — не независимые вопросы.
  ], h: 82mm),
  card([Статус выборок], [
    - Контрольная (n=70): без пересечений, использована 66 раз.
    - Она квази-подтверждающая, не нетронутая.
    - Отложенная (n=110) не открывалась.
  ], accent: steel, h: 82mm),
)

# Presentation plan — decisions, content, talk track (persisted 2026-12-18)

Deck: `paper/slides/presentation.typ` → `paper/slides/presentation.pdf` (plain Typst 16:9,
12 pages = title + 7 content + results-mirror + 3 backup; approaches merged into problem
slide per independent spec audit 2026-12-18). Numbers snapshot 2026-12-18 from
`paper/data/numbers.json`; terminology locked in `paper/ru-glossary.md`.

## Decisions (and why)

1. **Plain Typst, not Touying/Polylux and not Beamer.** Spec §2 adopts Typst slides; the
   Beamer `presentation.tex` in the spec folder needs a LaTeX engine (explicitly not used)
   and its `preamble.tex`/logo assets are absent. Plain Typst needs zero package fetches,
   compiles offline in milliseconds, and reuses the paper's vector figure PDFs directly.
   Upgrade path: wrap the same slide functions in Touying later if styling time allows —
   content/timings below stay valid.
2. **Russian throughout** (defense language per spec §5), glossary-locked terms:
   контрольная выборка, отложенная выборка, структурированное перечисление, кластеризованный
   по вопросам бутстрэп, уровень шума. Decimal commas in slide text (31,0; 0,026).
   **Known deviation:** figures 1–3 still carry English axis/title labels (paper figs);
   RU-labelled regeneration belongs to Phase C figure regeneration — do not mix languages
   beyond accepted proper names (LongMemEval, BM25, RRF) until then.
3. **Conclusion-driven titles** (spec §5 core rule): every content slide title is a finding,
   never «Результаты»/«Методология» bare. Results-mirror slide stays on screen for Q&A;
   no «Спасибо за внимание» slide (template rule).
4. **Numbers discipline:** slides show headline cells only (≤4 rows on slide 8); per-cell
   CIs/flips stay in the paper/backups. Dose slide (7) marks the dose curve pending rerun —
   update it (and slide 8 reasoning row) only via `gen_numbers.py` regeneration after
   Phase-A reruns land; never hand-edit numbers on slides.
5. **Timing:** 3–5 min talk ≈ 30 s/slide × 9 main slides (title not spoken); backups are not presented,
   only shown on question. Title slide is read while the hook is spoken (template guidance).

## Slide-by-slide content + say-line (≈30 s each)

| # | Title (finding) | Visual | Say (one line) |
|---|---|---|---|
| 1 | Титул | — | «Где на самом деле ломаются длинные диалоги» — один вопрос, четыре стадии отказа. |
| 2 | Точность в конце скрывает, где именно теряются баллы | pipeline in text + подходы одной строкой | Итоговый балл чинит не ту стадию; существующие подходы меряют итог, а не бюджет по стадиям. |
| 3 | Цель — бюджет ошибок по стадиям, а не точность в целом | goal + 4 infinitive tasks | Задачи зеркалятся слайдом «Итоги» в прошедшем времени. |
| 4 | Методология: три выборки и согласованные контроли | text schema | Дев-61 / контроль-70 (раскрыто повторное использование) / отложенные-110 не открывались; судья видит только ответ. |
| 5 | На коротких историях доминируют ошибки чтения, на длинных — смешанно | Fig.1 | 10/14 при всех опорных сессиях; расширение пака растит полноту, не точность. |
| 6 | Пересортировка тех же сессий точности не добавляет | Fig.2 | Ноль в шуме (−3,0/+1,0); доза дистракторов — после перезапуска на исправленных паках. |
| 7 | Перечисление помогает суммарно — с ценой по токенам и отказам | 4-row table | +23 суммарно не по одной ячейке; ≈5× токенов; scratchpad-аналог небезопасен по отказам (5/11). |
| 8 | Многошаговые методы не окупаются | Fig.3 | Извлечение ≈18 вызовов/вопрос и агенты 7–9/30 уступают одному проходу 23/30. |
| 9 | Итоги: четыре стадии измерены, две ждут перезапуска | mirror of slide 3 | Четыре результата в прошедшем времени + границы (синтетика, бюджетные читатели, LLM-судья). |
| A1 | Запасной A1: судья слеп к перечислению, человек ещё не разметил флипы | — | 48/50 слепая проверка (не человек), 0/52 без контекста, лист флипов ждёт человека. |
| A2 | Запасной A2: перечисление чинит подсчёт, но не агрегацию часов | — | Украшения 2→3 перечислением; часы 175/135 оба мимо 140; агент с открытой сессией «не знает». |
| A3 | Запасной A3: статистика честна по построению, выборка использована 66 раз | — | Кластеризованный бутстрэп, пороги шума, 66 использований, отложенные не открывались. |

## Anticipated questions (stub answers → backup slide)

- «Судья LLM — не подыгрывает ли он перечислению?» → Судья видит только финальный ответ;
  согласие 48/50 слепым проверяющим; ручная разметка флипов подготовлена (A1). Честно: человек ещё не разметил.
- «$n=35$ — это не шум?» → Именно поэтому pooled-контраст предзаявлен, ячейки по одной не решающие,
  пороги шума объявлены в §2 (A3).
- «Контрольная выборка использована 66 раз — это p-hacking?» → Раскрыто в тексте; отбор листинга
  сделан на разработке до контрольных ячеек; отложенные 110 не открывались (A3).
- «Почему не проверить на отложенных?» → Они резерв финальной оценки; вскрытие сейчас сожжёт дизайн (A3).
- «Второй читатель куда делся?» → Бесплатный маршрут закрыт посреди исследования; числа помечены
  историческими, замена не подставлялась (§2/§5 слайда).
- «Агент не открывает сессии?» → 26/44 ошибки — после открытия опорной сессии; навигация — только часть истории (§4.4/Fig.4 в отчёте).

## Update triggers

- Reruns land → slide 7 (dose curve), slide 8 reasoning row, slide 10 mirror if claims change.
- Human flip labelling done → A1 numbers (agreement/κ), §3 совпадение.
- Phase C RU figures → swap figure PDFs for RU-labelled regenerations (same filenames).
- Tag `v1.0-paper` created → slide 10 repo line becomes a concrete link/QR-less URL.
- Timed run-through ≥1 (user) → cut text not spoken; target ≤5 min main track.

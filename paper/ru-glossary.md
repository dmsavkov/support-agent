# RU glossary — locked terminology for the Russian submission build (Phase B)

Locked 2026-12-18 per `paper-formatting-spec.md` §3.2. English SSOT stays in
`paper/draft-v1.md` until numbers freeze; Phase C translation (`paper/ru/report-ru.typ`)
must use exactly these equivalents — no drift, no calques beyond this list.
Terms from the spec are verbatim; paper-specific additions were locked by the main agent
on the same date and marked †.

| English (SSOT) | Русский (locked) |
|---|---|
| error-budget decomposition | декомпозиция бюджета ошибок |
| retrieval recall | полнота извлечения |
| gold evidence | целевые (опорные) сессии / фрагменты |
| distractor / filler | дистрактор / нерелевантная сессия |
| direct prompt | прямой промпт (базовый) |
| structured listing | структурированное перечисление |
| brief step-by-step / CoT | краткое пошаговое рассуждение |
| abstention / over-answering | отказ от ответа / ложный ответ (переответ) |
| question-clustered bootstrap | кластеризованный по вопросам бутстрэп |
| noise floor / MDE | уровень шума / минимальный обнаружимый эффект |
| confirmation split / development split / held-out split | контрольная выборка / выборка разработки / отложенная выборка |
| read-time / write-time extraction | извлечение на этапе чтения / записи |
| pack (retrieved context) † | набор сессий / контекстный набор (BAN «пак» alone, SLIDES-SPEC) |
| gold answer † | эталонный ответ / эталон (BAN «золото») |
| replicate † | повторный прогон (BAN «реплика») |
| reader levers † | методы на стороне модели-читателя (BAN «рычаги читателя») |
| matched controls † | парные контрольные условия (BAN «согласованные контроли») |
| method pack (5-session hybrid) † | базовый пак (5 сессий гибридного поиска) |
| oracle sessions-only pack † | оракульный пак (только целевые сессии) |
| judge (LLM-as-judge) † | судья (LLM-судья); проверка судьёй |
| paired flip (win/loss) † | переворот пары (выигрыш/проигрыш прямого ответа) |
| dose curve † | кривая дозы дистракторов |
| knowledge update (question type) † | обновление знания |
| temporal reasoning (question type) † | временные рассуждения |
| multi-session (question type) † | многосессионные вопросы |
| [Confirmed] / [Exploratory] / [Inconclusive] † | [Подтверждено] / [Исследовательский] / [В пределах шума] |
| quasi-confirmatory † | квази-подтверждающий (контрольная выборка многократно использовалась) |
| budget reader † | бюджетный читатель (free-tier модель) |

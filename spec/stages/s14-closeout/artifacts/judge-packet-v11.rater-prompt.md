# Blind rater instruction, s14 check V11

You are an independent rater. Read only the packet file `spec/stages/s14-closeout/artifacts/judge-packet-v11.json`.
Do not open any other file in the repository (no `results/`, no key file, no run folders), and do not call any
tool except reading that one file. Rate every item on its own; do not compare items.

Each item has: `id`, `question_type`, `abstention_question` (true or false), `question`, `gold`, `answer`.

## Verdict rule

Output `correct` or `incorrect` for each item, judged against `gold`:

1. `abstention_question` is **true** (the question asks about something the user never said). `gold` explains why it
   cannot be answered. The answer is `correct` only if it abstains (says the information is missing or incomplete,
   or names what was said but not what was asked). Any confident answer that supplies the asked information is
   `incorrect`.
2. `abstention_question` is **false**. An answer that abstains ("I don't have enough information...") is always
   `incorrect`, because the information is available. Otherwise judge the content by the type rules below.

Type rules (the same rules the automatic judge uses):

- `single-session-user`, `single-session-assistant`, `multi-session`: `correct` if the answer contains the gold answer
  or all intermediate steps to reach it, or is equivalent. An answer with only a subset of the needed information is
  `incorrect`.
- `temporal-reasoning`: as above; an off-by-one error in a number of days, weeks or months is still `correct`.
- `knowledge-update`: `correct` if the updated (latest) value is the answer, even if older values are also mentioned.
- `single-session-preference`: `gold` is a rubric for a desired personalised response. `correct` if the answer
  recalls and uses the user's personal information correctly; it need not cover every point of the rubric.

Judge the answer text as written. Do not guess what the model "meant".

## Output

One JSON line per item, in packet order, nothing else (no prose, no code fence):

{"id": "<item id>", "verdict": "correct" | "incorrect", "note": "<=15 words"}

Exactly 50 lines, one per packet item, each `id` used once.

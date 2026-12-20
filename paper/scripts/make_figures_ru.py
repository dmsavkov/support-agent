"""Generate Russian Figures 1-4 for paper/ru/report-ru.typ from numbers.json (0 LLM calls).
Same data/logic as make_figures.py; only in-figure text is Russian (glossary-locked).
Run: python paper/scripts/make_figures_ru.py
"""
from __future__ import annotations
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper/figures"
OUT.mkdir(parents=True, exist_ok=True)
N = json.loads((ROOT / "paper/data/numbers.json").read_text(encoding="utf-8"))["cells"]
plt.rcParams.update({"font.size": 12, "figure.dpi": 200})

def save(fig, name):
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", pad_inches=0.1)
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)

# Fig1
c1 = N["F1_decomposition"]
order_a = [
    ("S14-NEM-CUR__fresh_v2_s_A72__rep1", "Короткие, основной\n5-сессионный (10/14)"),
    ("S14-ERN-CUR__fresh_v2_s_A72__rep1", "Короткие, второй\n(исторический) (7/12)"),
    ("S14-NEM-CUR__fresh_v2_m_A72__rep1", "Длинные, основной\n5-сессионный (10/20)"),
    ("S14-NEM-CUR__fresh_v2_m_A75__rep1", "Длинные, основной\n10-сессионный (11/20)"),
    ("S14-ERN-CUR__fresh_v2_m_A72__rep1", "Длинные, второй\n(исторический) (5/15)"),
    ("S14-ERN-CUR__fresh_v2_m_A75__rep1", "Длинные, второй\n(исторический) (6/14)"),
]
shares, labels = [], []
for key, lab in order_a:
    v = c1[key]
    shares.append(v["wrong_status"]["ALL"] / v["wrong"])
    labels.append(lab)
types = N["C2_oracle"]["NEM_goldonly_vs_A75method"]["by_type"]
order_b = ["temporal-reasoning", "multi-session", "knowledge-update",
           "single-session-user", "single-session-preference", "single-session-assistant"]
labels_b = ["рассуждение о времени", "несколько сессий", "обновление знаний",
            "одна сессия: пользователь", "одна сессия: предпочтение", "одна сессия: ассистент"]
nets = [types[t]["n"] and types[t]["net"] for t in order_b]
fig, axes = plt.subplots(1, 2, figsize=(8.0, 4.2))
axes[0].barh(labels[::-1], shares[::-1], color="#4c78a8")
for i, v in enumerate(shares[::-1]):
    axes[0].text(v + 0.02, i, f"{v * 100:.0f}%", va="center", fontsize=10.5)
axes[0].set_xlabel("Доля ошибок при всех опорных сессиях\nв пакете (k/n в подписях)")
axes[0].set_title("(а) Ошибки при всех опорных сессиях\n(контрольная выборка, n=35 на ячейку)", fontsize=13)
axes[0].set_xlim(0, 1.0)
axes[0].xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ",")))
axes[1].barh(labels_b[::-1], nets[::-1], color="#f58518")
for i, v in enumerate(nets[::-1]):
    axes[1].text(v + 0.2, i, (f"+{v:.0f}" if v > 0 else "0"), va="center", fontsize=10.5)
axes[1].set_xlim(0, 8.5)
axes[1].set_xlabel("Опорный пакет минус пакет из десяти\n(чистый прирост, правильных ответов)")
axes[1].set_title("(б) Прирост опорного пакета по типам\n(основной читатель, разработка, n=61)", fontsize=13)
fig.tight_layout()
save(fig, "fig1-decomposition-ru")

# Fig2
ch = N["chrono"]
cur_norm = sum(ch["direct_normal_reps"]) / len(ch["direct_normal_reps"])
cur_ch = sum(ch["direct_chrono_reps"]) / 2
tmp_norm = sum(ch["listing_normal_reps"]) / 2
tmp_ch = sum(ch["listing_chrono_reps"]) / 2
fig, ax = plt.subplots(figsize=(5.2, 3.4))
x = [0, 1]
b1 = ax.bar([i - 0.18 for i in x], [cur_norm, tmp_norm], width=0.36, label="Обычный порядок")
b2 = ax.bar([i + 0.18 for i in x], [cur_ch, tmp_ch], width=0.36, label="Хронологическая пересортировка")
for bars in (b1, b2):
    for r in bars:
        ax.annotate(f"{r.get_height():.1f}".replace(".", ","), (r.get_x() + r.get_width() / 2, r.get_height()),
                    ha="center", va="bottom", fontsize=10.5)
ax.set_xticks(x); ax.set_xticklabels(["Прямой промпт", "Перечисление"])
ax.set_ylabel("Правильных ответов (из 61)", fontsize=11)
ax.set_ylim(0, 56)
ax.tick_params(labelsize=10)
ax.set_title("Пересортировка: те же сессии и токены\n(разработка, n=61)", fontsize=11.5)
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2)
fig.tight_layout()
save(fig, "fig2-presentation-ru")

# Fig3
abl = N["ablation"]
def calls_per_q(arm):
    v = abl[arm]
    return sum(v["real_calls_per_run"]) / len(v["real_calls_per_run"]) / 61
pts = [
    ("Прямой (n=61)", calls_per_q("CUR"), abl["CUR"]["mean_correct"] / 61 * 100, False, (-124, 4)),
    ("Структурированное перечисление", calls_per_q("TEMP"), abl["TEMP"]["mean_correct"] / 61 * 100, False, (8, 11)),
    ("Перечисление без датировки", calls_per_q("SCRATCH"), abl["SCRATCH"]["mean_correct"] / 61 * 100, False, (8, -19)),
    ("Только датировка", calls_per_q("WORDS"), abl["WORDS"]["mean_correct"] / 61 * 100, False, (8, 7)),
    ("Краткое пошаговое рассуждение", calls_per_q("FREECOT"), abl["FREECOT"]["mean_correct"] / 61 * 100, False, (8, -19)),
    ("Низкий режим (+≈547 ток./вопрос)", calls_per_q("CUR"), 38.0 / 61 * 100, False, (8, 3)),
    ("Перечисление (подвыборка)", calls_per_q("TEMP"), 23 / 30 * 100, True, (6, 0)),
    ("Извлечение A", 541 / 30, 19 / 30 * 100, True, (-118, 4)),
    ("Извлечение B", 535 / 30, 20 / 30 * 100, True, (-118, 4)),
    ("Базовый агент (шагов/вопрос)", 7.2, 7 / 30 * 100, True, (6, 4)),
]
fig, ax = plt.subplots(figsize=(8.0, 5.4))
lab_y = {"Низкий режим (+≈547 ток./вопрос)": 69, "Перечисление (подвыборка)": 74, "Структурированное перечисление": 65,
         "Перечисление без датировки": 60, "Прямой (n=61)": 55, "Только датировка": 50,
         "Краткое пошаговое рассуждение": 45}
for lab, xv, yv, hollow, off in pts:
    ax.scatter(xv, yv, s=70, facecolors="none" if hollow else "#4c78a8",
               edgecolors="#4c78a8", linewidths=1.4)
    if lab in lab_y:
        ax.annotate(lab, (xv, yv), xytext=(2.9, lab_y[lab]), textcoords="data",
                    fontsize=10.5, clip_on=False,
                    arrowprops=dict(arrowstyle="-", lw=0.7, color="gray"))
    elif lab.startswith("Извлечение"):
        ax.annotate(lab, (xv, yv), xytext=(6, 0), textcoords="offset points", fontsize=10.5, clip_on=False)
    else:
        ax.annotate(lab, (xv, yv), fontsize=10.5, xytext=off, textcoords="offset points", clip_on=False)
ax.set_xscale("log")
ax.set_xticks([2, 5, 10, 20, 40])
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
ax.xaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))
ax.set_xlim(1.2, 45)
ax.set_ylim(14, 82)
ax.set_xlabel("Учтённые вызовы модели на вопрос\n(логарифмическая шкала)")
ax.set_ylabel("Точность (%) при указанном n")
ax.set_title("Стоимость и точность (границы учёта не суммируются)", fontsize=13)
ax.grid(alpha=0.25, which="both")
fig.tight_layout()
save(fig, "fig3-cost-accuracy-ru")

# Fig4
fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.8))
fig.subplots_adjust(left=0.24, right=0.98, top=0.84, bottom=0.30, wspace=0.5)
cats = ["Короткие, 5-сессионный\n(ошибок 14)", "Длинные, 5-сессионный\n(ошибок 20)"]
allv = [10, 10]; part = [3, 7]; absn = [1, 3]
axes[0].barh(cats, allv, label="Все опорные в пакете")
axes[0].barh(cats, part, left=allv, label="Часть опорных")
axes[0].barh(cats, absn, left=[a + p for a, p in zip(allv, part)], label="Нет опорных")
for i, (a, pp, b) in enumerate(zip(allv, part, absn)):
    for val, left in [(a, 0), (pp, a), (b, a + pp)]:
        if val >= 2:
            axes[0].text(left + val / 2, i, str(val), ha="center", va="center", fontsize=10.5, color="white")
        elif val == 1:
            axes[0].text(left + val + 0.3, i, str(val), ha="left", va="center", fontsize=10.5)
axes[0].set_xlabel("Ошибки прямого промпта\n(контрольная, первый повтор)")
axes[0].set_title("(а) Ошибки по наличию опорных сессий\nи длине истории (основной читатель)", fontsize=13)
h0, l0 = axes[0].get_legend_handles_labels()
ag = N["agents"]
cats2 = ["Базовый\n(ошибок 23)", "Расширенный\n(ошибок 21)"]
never = [ag["basic"]["never_opened"], ag["extended"]["never_opened"]]
notcited = [ag["basic"]["opened_not_cited"], ag["extended"]["opened_not_cited"]]
citedwrong = [ag["basic"]["opened_cited_wrong"], ag["extended"]["opened_cited_wrong"]]
axes[1].barh(cats2, never, label="Опорные не открыты", color="#9467bd")
axes[1].barh(cats2, notcited, left=never, label="Открыты, без ссылки", color="#e377c2")
axes[1].barh(cats2, citedwrong, left=[n + c for n, c in zip(never, notcited)], label="Открыты+ссылка, всё равно неверно", color="#8c564b")
for i, (a, pp, b) in enumerate(zip(never, notcited, citedwrong)):
    for val, left in [(a, 0), (pp, a), (b, a + pp)]:
        if val >= 2:
            axes[1].text(left + val / 2, i, str(val), ha="center", va="center", fontsize=10.5, color="white")
        elif val == 1:
            axes[1].text(left + val + 0.3, i, str(val), ha="left", va="center", fontsize=10.5)
axes[1].set_xlabel("Ошибки агентов\n(подвыборка разработки, пересчитано)")
axes[1].set_title("(б) Ошибки агентов по открытию\nи ссылке на опорные", fontsize=13)
h1, l1 = axes[1].get_legend_handles_labels()
fig.legend(h0 + h1, l0 + l1, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False, fontsize=10.5)
save(fig, "fig4-anatomy-ru")
print("wrote RU fig1-4 png+pdf")

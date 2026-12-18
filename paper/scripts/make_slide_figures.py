"""Slide-specific figure exports v2 (SLIDES-SPEC §3): Russian labels, slide geometry.

Reads paper/data/numbers.json only. Outputs paper/slides/figures/fig{1,2,3}_slide.pdf
(+ repo-qr.png). Fig.3 is the matched n=30 subset ONLY (listing baseline plotted);
the n=61 levers live on the levers table slide. Run: python paper/scripts/make_slide_figures.py
"""
from __future__ import annotations
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper/slides/figures"
OUT.mkdir(parents=True, exist_ok=True)
N = json.loads((ROOT / "paper/data/numbers.json").read_text(encoding="utf-8"))["cells"]
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 13,
    "axes.titlesize": 14, "axes.labelsize": 13,
    "xtick.labelsize": 12, "ytick.labelsize": 12,
})
STEEL, AMBER, RED = "#2B5C8F", "#D97706", "#B91C1C"

# Fig1 slide (11 x 3.4, 2-panel): (a) ALL-gold failure shares, (b) oracle gains (nonzero rows only)
c1 = N["F1_decomposition"]
order_a = [
    ("S14-NEM-CUR__fresh_v2_s_A72__rep1", "Короткие, осн. (10/14)"),
    ("S14-ERN-CUR__fresh_v2_s_A72__rep1", "Короткие, 2-й ист. (7/12)"),
    ("S14-NEM-CUR__fresh_v2_m_A72__rep1", "Длинные, осн. 5 (10/20)"),
    ("S14-NEM-CUR__fresh_v2_m_A75__rep1", "Длинные, осн. 10 (11/20)"),
    ("S14-ERN-CUR__fresh_v2_m_A72__rep1", "Длинные, 2-й ист. 5 (5/15)"),
    ("S14-ERN-CUR__fresh_v2_m_A75__rep1", "Длинные, 2-й ист. 10 (6/14)"),
]
shares, labels = [], []
for key, lab in order_a:
    v = c1[key]
    shares.append(v["wrong_status"]["ALL"] / v["wrong"])
    labels.append(lab)
types_ru = [("temporal-reasoning", "Временные +7"), ("multi-session", "Многосессионные +3"),
            ("knowledge-update", "Обновление знания +3")]
fig, axes = plt.subplots(1, 2, figsize=(11, 3.4), constrained_layout=True)
fig.set_constrained_layout_pads(wspace=0.28)
axes[0].barh(labels[::-1], shares[::-1], color=STEEL)
axes[0].set_xlim(0, 1.0)
axes[0].set_xlabel("Доля ошибок (подпись — k/n)")
axes[0].set_title("(а) Ошибки при полном наборе")
axes[1].barh([t[1] for t in types_ru][::-1],
             [N["C2_oracle"]["NEM_goldonly_vs_A75method"]["by_type"][t[0]]["net"] for t in types_ru][::-1],
             color=AMBER)
axes[1].set_xlabel("Правильных ответов")
axes[1].set_title("(б) Прирост оракула по типам")
fig.savefig(OUT / "fig1_slide.pdf", bbox_inches="tight", pad_inches=0.08)
plt.close(fig)

# Fig2 slide (8.6 x 3.4): chrono null with PER-BASELINE ±5 bands (Direct [30,40], Listing [31,5; 41,5])
ch = N["chrono"]
cur_norm = sum(ch["direct_normal_reps"]) / len(ch["direct_normal_reps"])
cur_ch = sum(ch["direct_chrono_reps"]) / 2
tmp_norm = sum(ch["listing_normal_reps"]) / 2
tmp_ch = sum(ch["listing_chrono_reps"]) / 2
fig, ax = plt.subplots(figsize=(8.6, 3.4), constrained_layout=True)
ax.add_patch(Rectangle((-0.45, cur_norm - 5), 0.9, 10, facecolor="#9CA3AF", alpha=0.35, zorder=0,
                       label="Зона шума ±5/61"))
ax.add_patch(Rectangle((0.55, tmp_norm - 5), 0.9, 10, facecolor="#9CA3AF", alpha=0.35, zorder=0))
x = [0, 1]
b1 = ax.bar([i - 0.18 for i in x], [cur_norm, tmp_norm], width=0.36, color=STEEL, label="Обычный порядок", zorder=3)
b2 = ax.bar([i + 0.18 for i in x], [cur_ch, tmp_ch], width=0.36, color=AMBER, label="Хронологический порядок", zorder=3)
for bars in (b1, b2):
    for r in bars:
        ax.annotate(f"{r.get_height():.1f}".replace(".", ","), (r.get_x() + r.get_width() / 2, r.get_height()),
                    ha="center", va="bottom", fontsize=12, zorder=4)
ax.set_xticks(x)
ax.set_xticklabels(["Прямой ответ", "Структурированное\nперечисление"])
ax.set_ylabel("Правильных ответов (из 61)")
ax.set_ylim(0, 46)
ax.set_xlim(-0.55, 1.55)
ax.legend(frameon=False, fontsize=11, loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=3)
fig.savefig(OUT / "fig2_slide.pdf", bbox_inches="tight", pad_inches=0.08)
plt.close(fig)

# Fig3 slide (8.6 x 3.4): matched n=30 subset ONLY, cost dimension in tick labels, % in bar labels
cats = ["Перечисление\n(база, 1 вызов)", "Извлечение A*\n≈18 вызовов", "Извлечение B*\n≈18 вызовов",
        "Агент базовый*\n≈7 шагов", "Агент расширенный*\nмногошаговый"]
vals = [76.7, 63.3, 66.7, 23.3, 30.0]
fracs = ["23/30", "19/30", "20/30", "7/30", "9/30"]
colors = [STEEL, AMBER, AMBER, RED, RED]
fig, ax = plt.subplots(figsize=(8.6, 3.4), constrained_layout=True)
bars = ax.bar(cats, vals, color=colors, width=0.62)
bars[1].set_hatch("///"); bars[2].set_hatch("///"); bars[3].set_hatch("\\\\\\"); bars[4].set_hatch("\\\\\\")
for r, f in zip(bars, fracs):
    ax.annotate(f"{r.get_height():.1f}".replace(".", ",") + f"% ({f})",
                (r.get_x() + r.get_width() / 2, r.get_height()), ha="center", va="bottom", fontsize=12)
ax.set_ylabel("Точность на подвыборке n=30, %")
ax.set_ylim(0, 92)
ax.tick_params(axis="x", labelsize=11)
fig.savefig(OUT / "fig3_slide.pdf", bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print("wrote", sorted(p.name for p in OUT.glob("*.pdf")))

# QR code to the public repo (results slide); skipped with warning if qrcode unavailable.
try:
    import qrcode
    qr = qrcode.QRCode(border=1)
    qr.add_data("https://github.com/dmsavkov/support-agent")
    qr.make(fit=True)
    qr.make_image(fill_color="#1F2937", back_color="white").save(OUT / "repo-qr.png")
    print("wrote repo-qr.png")
except Exception as e:
    print(f"WARNING QR skipped ({e}); pip install qrcode to enable")

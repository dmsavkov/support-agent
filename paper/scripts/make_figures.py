"""Generate paper Figures 1-4 from paper/data/numbers.json (0 LLM calls).

Run gen_numbers.py first. Saves PNG (Markdown draft) + PDF (LaTeX) per figure.
Figure 2 is single-panel: pending dose/factorial cells live in the caption/[TBD]
registry, never baked into an image. Run: python paper/scripts/make_figures.py
"""
from __future__ import annotations
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper/figures"
OUT.mkdir(parents=True, exist_ok=True)
N = json.loads((ROOT / "paper/data/numbers.json").read_text(encoding="utf-8"))["cells"]
plt.rcParams.update({"font.size": 9, "figure.dpi": 200})

def save(fig, name):
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)

# Fig1a shares from F1 decomposition counts
c1 = N["F1_decomposition"]
order_a = [
    ("S14-NEM-CUR__fresh_v2_s_A72__rep1", "Short, primary\n5-pack (10/14)"),
    ("S14-ERN-CUR__fresh_v2_s_A72__rep1", "Short, secondary\n(historical) (7/12)"),
    ("S14-NEM-CUR__fresh_v2_m_A72__rep1", "Med/long, primary\n5-pack (10/20)"),
    ("S14-NEM-CUR__fresh_v2_m_A75__rep1", "Med/long, primary\n10-pack (11/20)"),
    ("S14-ERN-CUR__fresh_v2_m_A72__rep1", "Med/long, secondary\n(historical) (5/15)"),
    ("S14-ERN-CUR__fresh_v2_m_A75__rep1", "Med/long, secondary\n(historical) (6/14)"),
]
shares = []
labels = []
for key, lab in order_a:
    v = c1[key]
    shares.append(v["wrong_status"]["ALL"] / v["wrong"])
    labels.append(lab)
types = N["C2_oracle"]["NEM_goldonly_vs_A75method"]["by_type"]
order_b = ["temporal-reasoning", "multi-session", "knowledge-update",
           "single-session-user", "single-session-preference", "single-session-assistant"]
nets = [types[t]["n"] and types[t]["net"] for t in order_b]
fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.6))
axes[0].barh(labels[::-1], shares[::-1], color="#4c78a8")
for i, v in enumerate(shares[::-1]):
    axes[0].text(v + 0.02, i, f"{v * 100:.0f}%", va="center", fontsize=8)
axes[0].set_xlabel("Share of failures with ALL gold in pack\n(k/n in label)")
axes[0].set_title("(a) Failures with ALL gold\n(confirmation, n=35/cell)", fontsize=10)
axes[0].set_xlim(0, 1.0)
axes[1].barh([t.replace("-", " ") for t in order_b][::-1], nets[::-1], color="#f58518")
for i, v in enumerate(nets[::-1]):
    axes[1].text(v + 0.2, i, (f"+{v:.0f}" if v > 0 else "0"), va="center", fontsize=8)
axes[1].set_xlim(0, 8.5)
axes[1].set_xlabel("Oracle minus 10-pack\n(paired net, correct questions)")
axes[1].set_title("(b) Oracle gain by type\n(primary reader, development, n=61)", fontsize=10)
fig.tight_layout()
save(fig, "fig1-decomposition")

# Fig2 single panel: chrono null, value-labelled bars, no band
ch = N["chrono"]
cur_norm = sum(ch["direct_normal_reps"]) / len(ch["direct_normal_reps"])
cur_ch = sum(ch["direct_chrono_reps"]) / 2
tmp_norm = sum(ch["listing_normal_reps"]) / 2
tmp_ch = sum(ch["listing_chrono_reps"]) / 2
fig, ax = plt.subplots(figsize=(5.2, 3.4))
x = [0, 1]
b1 = ax.bar([i - 0.18 for i in x], [cur_norm, tmp_norm], width=0.36, label="Normal order")
b2 = ax.bar([i + 0.18 for i in x], [cur_ch, tmp_ch], width=0.36, label="Chronological reorder")
for bars in (b1, b2):
    for r in bars:
        ax.annotate(f"{r.get_height():.1f}", (r.get_x() + r.get_width() / 2, r.get_height()),
                    ha="center", va="bottom", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels(["Direct", "Structured\nlisting"])
ax.set_ylabel("Correct questions (of 61)")
ax.set_ylim(0, 50)
ax.set_title("Reorder null: identical sessions/tokens\n(development, n=61)", fontsize=10)
ax.legend(frameon=True, facecolor="white", framealpha=0.9, loc="upper left")
fig.tight_layout()
save(fig, "fig2-presentation")

# Fig3 cost-accuracy, short labels inside expanded axes
abl = N["ablation"]
def calls_per_q(arm):
    v = abl[arm]
    return sum(v["real_calls_per_run"]) / len(v["real_calls_per_run"]) / 61
pts = [
    ("Direct (n=61)", calls_per_q("CUR"), abl["CUR"]["mean_correct"] / 61 * 100, False, (-124, 4)),
    ("Structured listing", calls_per_q("TEMP"), abl["TEMP"]["mean_correct"] / 61 * 100, False, (8, 11)),
    ("Generic scratchpad", calls_per_q("SCRATCH"), abl["SCRATCH"]["mean_correct"] / 61 * 100, False, (8, -19)),
    ("Wording-only", calls_per_q("WORDS"), abl["WORDS"]["mean_correct"] / 61 * 100, False, (8, 7)),
    ("Brief step-by-step", calls_per_q("FREECOT"), abl["FREECOT"]["mean_correct"] / 61 * 100, False, (8, -19)),
    ("Low reasoning (+~547 tok/q)", calls_per_q("CUR"), 38.0 / 61 * 100, False, (8, 3)),
    ("Structured listing (subset)", calls_per_q("TEMP"), 23 / 30 * 100, True, (6, 0)),
    ("Extraction A (extract-only)", 541 / 30, 19 / 30 * 100, True, (-118, 4)),
    ("Extraction B (extract-only)", 535 / 30, 20 / 30 * 100, True, (-118, 4)),
    ("Basic agent (steps/q)", 7.2, 7 / 30 * 100, True, (6, 4)),
]
fig, ax = plt.subplots(figsize=(8.6, 4.9))
lab_y = {"Low reasoning (+~547 tok/q)": 69, "Structured listing (subset)": 74, "Structured listing": 65,
         "Generic scratchpad": 60, "Direct (n=61)": 55, "Wording-only": 50,
         "Brief step-by-step": 45}
for lab, xv, yv, hollow, off in pts:
    ax.scatter(xv, yv, s=70, facecolors="none" if hollow else "#4c78a8",
               edgecolors="#4c78a8", linewidths=1.4)
    if lab in lab_y:
        ax.annotate(lab, (xv, yv), xytext=(2.9, lab_y[lab]), textcoords="data",
                    fontsize=8, clip_on=False,
                    arrowprops=dict(arrowstyle="-", lw=0.7, color="gray"))
    else:
        ax.annotate(lab, (xv, yv), fontsize=8, xytext=off, textcoords="offset points", clip_on=False)
ax.set_xscale("log")
ax.set_xlim(1.2, 45)
ax.set_ylim(14, 82)
ax.set_xlabel("Usable model calls per question (log scale; hollow = different/lower-bound scope, see caption)")
ax.set_ylabel("Accuracy (%) on stated n")
ax.set_title("Cost–accuracy plane (development/subset points; scopes never summed)", fontsize=10)
ax.grid(alpha=0.25, which="both")
fig.tight_layout()
save(fig, "fig3-cost-accuracy")

# Fig4 anatomy, legends below panels
fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.6))
cats = ["Short, 5-pack\n(wrong 14)", "Med/long, 5-pack\n(wrong 20)"]
allv = [10, 10]; part = [3, 7]; absn = [1, 3]
axes[0].barh(cats, allv, label="ALL gold in pack")
axes[0].barh(cats, part, left=allv, label="PARTIAL")
axes[0].barh(cats, absn, left=[a + p for a, p in zip(allv, part)], label="ABSENT")
axes[0].set_xlabel("Direct-prompt failures (confirmation, first replicate)")
axes[0].set_title("(a) Failures by gold presence × setting\n(primary reader)", fontsize=10)
axes[0].legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3)
ag = N["agents"]
cats2 = ["Basic agent\n(failures 23)", "Extended agent\n(failures 21)"]
never = [ag["basic"]["never_opened"], ag["extended"]["never_opened"]]
notcited = [ag["basic"]["opened_not_cited"], ag["extended"]["opened_not_cited"]]
citedwrong = [ag["basic"]["opened_cited_wrong"], ag["extended"]["opened_cited_wrong"]]
axes[1].barh(cats2, never, label="Never opened gold")
axes[1].barh(cats2, notcited, left=never, label="Opened, not cited")
axes[1].barh(cats2, citedwrong, left=[n + c for n, c in zip(never, notcited)], label="Opened+cited, still wrong")
axes[1].set_xlabel("Agent failures (development subset, recomputed)")
axes[1].set_title("(b) Agent failures by opened/cited gold", fontsize=10)
axes[1].legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2)
fig.tight_layout()
save(fig, "fig4-anatomy")
print("wrote fig1-4 png+pdf; chrono", cur_norm, cur_ch, tmp_norm, tmp_ch)

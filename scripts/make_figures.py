"""Draw the figures from the CSV files written by R/run_nma.R.

Run from the repository root:  python scripts/make_figures.py
Needs: pandas, numpy, matplotlib.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = "figures"
os.makedirs(OUT, exist_ok=True)

FOCAL = "#0B5C8C"      # this reproduction
GREY = "#5A5A5A"       # published values
LIGHT = "#B8B8B8"

LABEL = {
    "PBO": "Placebo",
    "ADA160/80": "Adalimumab 160/80 mg",
    "FIL100": "Filgotinib 100 mg",
    "FIL200": "Filgotinib 200 mg",
    "GOL200/100": "Golimumab 200/100 mg",
    "INF10": "Infliximab 10 mg/kg",
    "INF5": "Infliximab 5 mg/kg",
    "OZA0.92": "Ozanimod 0.92 mg",
    "TOF10": "Tofacitinib 10 mg",
    "UPA45": "Upadacitinib 45 mg",
    "UST6": "Ustekinumab 6 mg/kg",
    "VED300": "Vedolizumab 300 mg",
}


def style(base=11):
    plt.rcParams.update({
        "font.size": base, "axes.labelsize": base, "axes.titlesize": base,
        "xtick.labelsize": base - 1, "ytick.labelsize": base - 1,
        "legend.fontsize": base - 1, "legend.frameon": False,
        "axes.spines.top": False, "axes.spines.right": False,
        "xtick.direction": "out", "ytick.direction": "out",
        "axes.titleweight": "regular", "axes.titlelocation": "left",
        "savefig.dpi": 400, "savefig.bbox": "tight",
        "pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "DejaVu Sans",
    })


def fig_network(path=f"{OUT}/fig1_network.png", width=4.4):
    d = pd.read_csv("data/arm_level_bio_naive_induction_remission.csv")
    nodes = d.groupby("arm").agg(patients=("n_randomised", "sum"),
                                 trials=("study", "nunique"))
    others = sorted([a for a in nodes.index if a != "PBO"],
                    key=lambda a: -nodes.loc[a, "patients"])
    ang = np.linspace(np.pi / 2, np.pi / 2 - 2 * np.pi, len(others), endpoint=False)
    pos = {a: (np.cos(t), np.sin(t)) for a, t in zip(others, ang)}
    pos["PBO"] = (0.0, 0.0)
    fig, ax = plt.subplots(figsize=(width, width * 0.92))
    for a in others:
        x, y = pos[a]
        ax.plot([0, x], [0, y], color=LIGHT, lw=0.8 + 1.6 * nodes.loc[a, "trials"],
                solid_capstyle="round", zorder=1)
    for a in nodes.index:
        x, y = pos[a]
        ax.scatter([x], [y], s=20 + 0.16 * nodes.loc[a, "patients"],
                   color=FOCAL if a == "PBO" else "white",
                   edgecolor=FOCAL, linewidth=1.5, zorder=3)
        if a == "PBO":
            pass
        else:
            ha = "center" if abs(x) < 0.2 else ("left" if x > 0 else "right")
            va = "bottom" if y > 0.9 else ("top" if y < -0.9 else "center")
            ax.text(x * 1.2, y * 1.2, a, ha=ha, va=va)
    ax.scatter([1.0], [-1.3], s=45, color=FOCAL, edgecolor=FOCAL)
    ax.text(1.12, -1.3, "placebo", va="center", ha="left")
    ax.set_xlim(-1.75, 1.75)
    ax.set_ylim(-1.45, 1.45)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(path)
    return fig


def fig_reproduction(path=f"{OUT}/fig2_reproduction.png", width=5.2, height=4.6):
    c = pd.read_csv("results/comparison_with_published.csv")
    c = c.sort_values("published_OR", ascending=True).reset_index(drop=True)
    y = np.arange(len(c))
    fig, ax = plt.subplots(figsize=(width, height))
    off = 0.17
    ax.hlines(y + off, c.published_CrI_lower, c.published_CrI_upper, color=GREY, lw=1.1)
    ax.plot(c.published_OR, y + off, "D", ms=4.5, mfc="white", mec=GREY, mew=1.2,
            label="Published (read from figure)")
    ax.hlines(y - off, c.CrI_lower, c.CrI_upper, color=FOCAL, lw=1.8)
    ax.plot(c.OR_median, y - off, "o", ms=5.2, color=FOCAL,
            label="This reproduction")
    ax.axvline(1, color="black", lw=0.7, ls=(0, (3, 2)))
    ax.set_xscale("log")
    ticks = [0.5, 1, 2, 4, 8, 16, 32]
    ax.set_xticks(ticks)
    ax.set_xticklabels([str(t) for t in ticks])
    ax.minorticks_off()
    ax.set_yticks(y)
    ax.set_yticklabels([LABEL[t] for t in c.treatment])
    ax.set_xlim(0.45, 36)
    ax.set_ylim(-0.7, len(c) + 0.9)
    ax.set_xlabel("Odds ratio vs placebo, clinical remission (log scale)")
    ax.legend(loc="upper left", handlelength=1.4, borderaxespad=0.2)
    fig.savefig(path)
    return fig


def fig_convergence(path=f"{OUT}/fig3_convergence.png", width=5.2, height=4.6):
    t = pd.read_csv("results/trace_random_effects.csv")
    cols = ["#0B5C8C", "#7A7A7A", "#C98B00"]
    fig, axs = plt.subplots(2, 1, figsize=(width, height), sharex=True)
    for ax, v, lab in zip(axs, ["sd", "UPA45"],
                          ["Between-trial SD", "OR, upadacitinib 45 mg"]):
        for k, col, ls in zip(sorted(t.chain.unique()), cols, ["-", "-", "-"]):
            s = t[t.chain == k]
            ax.plot(s.iter, s[v], color=col, lw=0.4, alpha=0.8, label=f"Chain {k}")
        ax.set_ylabel(lab)
        if v == "UPA45":
            ax.set_yscale("log")
            ax.set_yticks([2, 5, 10, 20, 40])
            ax.set_yticklabels(["2", "5", "10", "20", "40"])
            ax.minorticks_off()
    axs[1].set_xlabel("Saved iteration (every 10th retained draw)")
    axs[0].legend(loc="upper right", ncol=3, handlelength=1.2, columnspacing=0.8)
    fig.tight_layout()
    fig.savefig(path)
    return fig


if __name__ == "__main__":
    style(11)
    fig_network()
    fig_reproduction()
    fig_convergence()
    print("figures written to", OUT)

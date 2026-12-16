"""Poster-sized versions of the figures, drawn from the CSV files in results/.

Run from the repository root (after Rscript R/run_nma.R):
    python scripts/make_poster_figures.py
Needs: pandas, numpy, matplotlib.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_figures as mf  # noqa: E402  (reuses labels, colours and the network drawing)

OUT = "figures"
FOCAL, GREY, AMBER, BLACK = mf.FOCAL, mf.GREY, "#C98B00", "#111111"
TICKS = [0.5, 1, 2, 4, 8, 16, 32]


def _logaxis(ax):
    ax.set_xscale("log")
    ax.set_xticks(TICKS)
    ax.set_xticklabels([str(t) for t in TICKS])
    ax.minorticks_off()


def poster_forest(path=f"{OUT}/poster_forest.png", width=4.9, height=4.4):
    """Hero figure: this reproduction against the published estimates."""
    c = pd.read_csv("results/comparison_with_published.csv")
    c = c.sort_values("published_OR").reset_index(drop=True)
    y = np.arange(len(c))
    off = 0.18
    fig, ax = plt.subplots(figsize=(width, height))
    ax.axvspan(0.45, 1, color="#F1F1F1", zorder=0)
    ax.hlines(y + off, c.published_CrI_lower, c.published_CrI_upper, color=GREY, lw=1.4)
    ax.plot(c.published_OR, y + off, "D", ms=5.5, mfc="white", mec=GREY, mew=1.4,
            label="Published (read from figure)")
    ax.hlines(y - off, c.CrI_lower, c.CrI_upper, color=FOCAL, lw=2.4)
    ax.plot(c.OR_median, y - off, "o", ms=6.5, color=FOCAL, label="This reproduction")
    ax.axvline(1, color=BLACK, lw=0.9, ls=(0, (3, 2)))
    _logaxis(ax)
    ax.set_yticks(y)
    ax.set_yticklabels([mf.LABEL[t] for t in c.treatment])
    ax.set_xlim(0.45, 36)
    ax.set_ylim(-0.6, len(c) + 0.9)
    ax.set_xlabel("Odds ratio vs placebo (log scale)")
    ax.legend(loc="upper right", handlelength=1.2, borderaxespad=0.1,
              bbox_to_anchor=(1.0, 1.02))
    fig.subplots_adjust(left=0.40, right=0.98, top=0.99, bottom=0.14)
    fig.savefig(path)
    return fig


def poster_robustness(path=f"{OUT}/poster_robustness.png", width=4.9, height=4.2):
    """Same odds ratios under four analyses (medians / point estimates only)."""
    ore = pd.read_csv("results/odds_ratios_vs_placebo.csv")
    sens = pd.read_csv("results/sensitivity_halfnormal_sd_prior.csv")
    freq = pd.read_csv("results/frequentist_check_netmeta.csv")
    re_ = ore[ore.model == "RE"].set_index("treatment").OR_median
    fe = ore[ore.model == "FE"].set_index("treatment").OR_median
    hn = sens.set_index("treatment").OR_median
    fq = freq.set_index("treatment").OR
    order = re_.sort_values().index
    y = np.arange(len(order))
    fig, ax = plt.subplots(figsize=(width, height))
    ax.axvline(1, color=BLACK, lw=0.9, ls=(0, (3, 2)))
    ax.plot(fe[order], y, "^", ms=7, color=GREY, label="Fixed effect")
    ax.plot(fq[order], y, "D", ms=6, mfc="white", mec=BLACK, mew=1.3,
            label="Frequentist")
    ax.plot(hn[order], y, "s", ms=6, color=AMBER, label="Random effects, half-normal")
    ax.plot(re_[order], y, "o", ms=7, color=FOCAL, label="Random effects, uniform (main)")
    _logaxis(ax)
    ax.set_xlim(0.9, 14)
    ax.set_yticks(y)
    ax.set_yticklabels([mf.LABEL[t] for t in order])
    ax.set_ylim(-0.7, len(order) - 0.3)
    ax.set_xlabel("Odds ratio vs placebo (log scale)")
    h, l = ax.get_legend_handles_labels()
    fig.legend(h[::-1], l[::-1], loc="upper left", ncol=1, bbox_to_anchor=(0.0, 1.0),
               handletextpad=0.2, labelspacing=0.2, frameon=False)
    fig.subplots_adjust(left=0.40, right=0.98, top=0.78, bottom=0.16)
    fig.savefig(path)
    return fig


def poster_trace(path=f"{OUT}/poster_trace.png", width=4.9, height=2.4):
    t = pd.read_csv("results/trace_random_effects.csv")
    cols = [FOCAL, "#7A7A7A", AMBER]
    fig, axs = plt.subplots(1, 2, figsize=(width, height))
    for ax, v, lab in zip(axs, ["sd", "UPA45"],
                          ["Between-trial SD", "Odds ratio, upadacitinib"]):
        for k, col in zip(sorted(t.chain.unique()), cols):
            s = t[t.chain == k]
            ax.plot(s.iter, s[v], color=col, lw=0.35, alpha=0.85)
        ax.set_title(lab)
        ax.set_xlabel("Saved draw")
        if v == "UPA45":
            ax.set_yscale("log")
            ax.set_yticks([2, 5, 10, 20, 40])
            ax.set_yticklabels(["2", "5", "10", "20", "40"])
            ax.minorticks_off()
        ax.set_xticks([0, 5000, 10000])
        ax.set_xticklabels(["0", "5k", "10k"])
    fig.tight_layout(w_pad=1.2)
    fig.savefig(path)
    return fig


def poster_network(path=f"{OUT}/poster_network.png"):
    return mf.fig_network(path=path, width=4.6)


if __name__ == "__main__":
    mf.style(12)
    os.makedirs(OUT, exist_ok=True)
    poster_forest()
    poster_robustness()
    poster_trace()
    poster_network()
    print("poster figures written to", OUT)

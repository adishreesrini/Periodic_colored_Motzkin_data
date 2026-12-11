#!/usr/bin/env python3
"""Recreate Figure 5 from the archived finite-size scaling tables."""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FixedLocator, NullFormatter, ScalarFormatter
import scienceplots  # noqa: F401

from read_table import read_table


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "finite_size_scaling"


def spin_wave_gap(lengths):
    return 2 * np.sin(np.pi / (lengths * (lengths - 1))) ** 2


def read_mixed_sign_minima():
    minima = {}
    for spin in (2, 3):
        path = DATA / "mixed_sign" / f"s{spin}.dat"
        points = [(int(row["N"]), float(row["energy"])) for row in read_table(path)]
        minima[spin] = np.asarray(sorted(points)).T
    return minima


def read_necklace_branches():
    branches = defaultdict(list)
    for spin in (2, 3):
        path = DATA / "necklace" / f"s{spin}_multiple_flat_steps.dat"
        for row in read_table(path):
            branches[spin, int(row["flat-steps"])].append((int(row["N"]), float(row["energy"])))
    return {key: np.asarray(sorted(points)).T for key, points in branches.items()}


def draw_gap_panel(ax, *, include_s1_extension):
    balanced = DATA / "balanced"
    samples = {
        spin: np.loadtxt(balanced / f"gap_s_{spin}_m_0.dat", delimiter="\t", unpack=True)
        for spin in (1, 2, 3)
    }
    if include_s1_extension:
        extension = np.loadtxt(balanced / "s1_extension.dat", delimiter="\t", unpack=True)
        samples[1] = np.concatenate((samples[1], extension), axis=1)
    mixed_sign = read_mixed_sign_minima()
    max_length = 24

    balanced_handles = []
    exponent_handles = []
    exponents = []
    for s, color, marker in (
        (1, "#6d3c84", "v"), (2, "#27649b", "o"), (3, "#ad432e", "s"),
    ):
        lengths, gaps = samples[s]
        shown = (lengths >= 5) & (lengths <= max_length)
        fit = shown & (lengths >= (10 if s == 1 else 5))
        slope, intercept = np.polyfit(np.log(lengths[fit]), np.log(gaps[fit]), 1)
        fit_lengths = np.geomspace(lengths[fit].min(), lengths[fit].max(), 120)
        ax.loglog(fit_lengths, np.exp(intercept) * fit_lengths**slope,
                  "--", linewidth=.7, color=color)
        points, = ax.loglog(
            lengths[shown], gaps[shown], linestyle="none", marker=marker,
            color=color, markersize=5.0 if s == 2 else 3.7,
            markeredgecolor="black", markeredgewidth=.35,
            label=rf"$\bm{{Q}}=\bm{{0}},\ s={s}$",
        )
        balanced_handles.append(points)
        exponent_handles.append(points)
        exponents.append(-slope)

    for s, color, marker, charge in (
        (2, "#147d72", "P", r"(1,-1)"),
        (3, "#b07d16", "X", r"(1,0,-1)"),
    ):
        lengths, gaps = mixed_sign[s]
        shown = (lengths >= 5) & (lengths <= max_length)
        slope, intercept = np.polyfit(np.log(lengths[shown]), np.log(gaps[shown]), 1)
        fit_lengths = np.geomspace(lengths[shown].min(), lengths[shown].max(), 120)
        ax.loglog(fit_lengths, np.exp(intercept) * fit_lengths**slope,
                  "--", linewidth=.7, color=color)
        points, = ax.loglog(
            lengths[shown], gaps[shown], linestyle="none", marker=marker,
            color=color, markersize=3.6, markeredgecolor="black",
            markeredgewidth=.35,
            label=rf"$\bm{{Q}}={charge},\ s={s}$", zorder=4,
        )
        balanced_handles.append(points)
        exponent_handles.append(points)
        exponents.append(-slope)

    n = np.geomspace(5, max_length, 160)
    spin_wave, = ax.loglog(n, spin_wave_gap(n), color="#222222", linewidth=.9,
                           label=r"$m=N-1$ spin wave")
    asymptotic_n = np.geomspace(np.sqrt(5 * max_length), max_length, 100)
    ax.loglog(asymptotic_n, 2 * np.pi**2 / asymptotic_n**4, color="#777777",
              linewidth=.8)
    label_n = 22
    ax.annotate(
        r"$2\pi^2/N^4$", (label_n, 2 * np.pi**2 / label_n**4),
        xytext=(-2, -4), textcoords="offset points", ha="right", va="top",
        color="#555555",
    )
    one_flat = DATA / "necklace" / "gap_s_2_s_3_m_N-1.dat"
    one_n, one_gap = np.loadtxt(one_flat, delimiter="\t", unpack=True)
    shown = (one_n >= 5) & (one_n <= max_length)
    necklace, = ax.loglog(
        one_n[shown], one_gap[shown], linestyle="none", marker="D",
        markerfacecolor="#00A087", markeredgecolor="black",
        markeredgewidth=.35, markersize=2.8, label=r"$m=N-1$, $s=2,3$",
    )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(4.7, 25)
    ax.set_ylim(bottom=.62 * 2 * np.pi**2 / max_length**4,
                top=1.65 * ax.get_ylim()[1])
    ax.set_xticks([5, 6, 8, 10, 12, 16, 20, 24])
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel(r"chain length $N$", labelpad=2)
    ax.set_ylabel(r"gap $\Delta$", labelpad=2)
    ax.tick_params(axis="both", which="major", pad=1.5)
    ax.grid(axis="y", color="#d9dce0", linewidth=.35)

    main_legend = ax.legend(
        handles=[*balanced_handles, necklace, spin_wave], loc="lower left",
        frameon=False, handlelength=1.15, handletextpad=.35,
        borderaxespad=.2, labelspacing=.21,
    )
    ax.add_artist(main_legend)
    ax.legend(
        handles=exponent_handles,
        labels=[rf"$z={z:.2f}$" for z in exponents],
        title="fit exponent", loc="upper right", frameon=False,
        handlelength=.8,
        handletextpad=.3, labelspacing=.24, borderaxespad=.15,
    )


def draw_necklace_panel(ax, spin, branches, styles, n_max, *, show_legend=False):
    ticks = [2**power for power in range(2, n_max.bit_length())]
    if n_max > 1.3 * ticks[-1]:
        ticks.append(n_max)
    ax.axhline(1, color="#262626", linewidth=.65, linestyle="--",
               label=r"$d=1$ (exact)")
    for flat_steps, (color, marker) in styles.items():
        if (spin, flat_steps) not in branches:
            continue
        lengths, gaps = branches[spin, flat_steps]
        marks = list(np.flatnonzero(np.isin(lengths, ticks))) if flat_steps == 2 else 1
        ax.plot(
            lengths, gaps / spin_wave_gap(lengths), color=color,
            marker=marker, markersize=3.7 if marker == "o" else 2.8,
            linewidth=.65, markeredgecolor="black", markeredgewidth=.35,
            markevery=marks, label=rf"$d={flat_steps}$",
        )
    ax.set_xscale("log")
    ax.set_xlim(3.85, n_max * 1.06)
    ax.set_ylim(.40, 3.88)
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_yticks([1, 2, 3])
    ax.yaxis.set_major_formatter(ScalarFormatter())
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.text(.5, .965, rf"$s={spin}$", transform=ax.transAxes,
            ha="center", va="top", fontsize=plt.rcParams["axes.titlesize"])
    ax.set_xlabel(r"chain length $N$", labelpad=2)
    ax.tick_params(axis="both", which="major", pad=1.5)
    ax.grid(axis="y", color="#d9dce0", linewidth=.35)
    if show_legend:
        ax.legend(
            loc="lower right", ncol=2, frameon=False,
            handletextpad=.35, handlelength=1.25, columnspacing=.65,
            labelspacing=.28, borderaxespad=.65,
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-s1-extension", action="store_true",
                        help="Include N=23 and 24 in the s=1 balanced data and fit.")
    args = parser.parse_args()
    suffix = "_s1_to_N24" if args.include_s1_extension else ""
    out = ROOT / "figures" / f"motzkin_pbc_gap_scaling_three_panel{suffix}.pdf"
    styles = {
        2: ("#6d3c84", "o"),
        3: ("#27649b", "s"),
        4: ("#ad432e", "^"),
    }
    branches = read_necklace_branches()
    n_max = int(max(lengths.max() for lengths, _ in branches.values()))

    plt.style.use("science")
    plt.rcParams.update({
        "text.usetex": True,
        "text.latex.preamble": r"\usepackage{bm}",
        "font.size": 6,
        "axes.labelsize": 8,
        "axes.titlesize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "legend.title_fontsize": 7,
        "savefig.bbox": None,
        "pdf.fonttype": 42,
    })
    fig, axes = plt.subplots(1, 3, figsize=(510 / 72, 210 / 72))
    fig.subplots_adjust(left=.067, right=.982, bottom=.113, top=.961, wspace=.16)

    draw_gap_panel(axes[0], include_s1_extension=args.include_s1_extension)
    draw_necklace_panel(axes[1], 2, branches, styles, n_max)
    draw_necklace_panel(axes[2], 3, branches, styles, n_max, show_legend=True)
    axes[1].set_ylabel(r"ratio $\Delta_{N-d}/\Delta_{N-1}$", labelpad=2)
    axes[2].set_ylabel(r"ratio $\Delta_{N-d}/\Delta_{N-1}$", labelpad=2)
    axes[2].tick_params(axis="y", labelleft=False)
    for ax, label in zip(axes, ("(a)", "(b)", "(c)")):
        ax.text(.035, .965, label, transform=ax.transAxes,
                ha="left", va="top", fontsize=plt.rcParams["axes.titlesize"])

    fig.savefig(out)
    fig.savefig(out.with_suffix(".png"), dpi=320)
    print(f"Saved {out} (510 pt wide)")


if __name__ == "__main__":
    main()

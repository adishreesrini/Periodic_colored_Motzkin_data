#!/usr/bin/env python3
"""Recreate Figure 4 from the archived charge-sector energies."""
from __future__ import annotations

from itertools import groupby
import math
from pathlib import Path
from string import ascii_lowercase

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.markers import MarkerStyle
from matplotlib.patches import Rectangle
from matplotlib.ticker import FixedLocator, LogFormatterMathtext, NullLocator
from matplotlib.transforms import Affine2D
import scienceplots  # noqa: F401  Registers the "science" style.

from read_table import read_table

ROOT = Path(__file__).resolve().parents[1]
PANELS = {1: (6, 7, 8), 2: (5, 6, 7), 3: (7, 8, 9)}
STYLES = {
    "nonnegative": ("#32648e", "o", r"Nonnegative, $m<N-1$"),
    "one_flat": ("#be592c", "o", r"Nonnegative, $m=N-1$"),
    "mixed_sign": ("#147951", "D", "Mixed signs"),
}
MINIMUM = "#b4272b"
GLOBAL_GAP = "#702b91"


def panel_rows(s, n):
    table = ROOT / "charge_sector_energies" / f"s{s}" / f"N{n}.dat"
    rows = []
    for row in read_table(table):
        charge_l1 = int(row["charge_l1"])
        if int(row["Q1"]) < 0 < int(row[f"Q{s}"]):
            sector_type = "mixed_sign"
        elif charge_l1 == n - 1:
            sector_type = "one_flat"
        else:
            sector_type = "nonnegative"
        rows.append({
            "sector_index": int(row["sector_index"]),
            "charge_l1": charge_l1,
            "sector_type": sector_type,
            "energy": float(row["energy"]),
        })
    return rows


def draw_panel(ax, s, n, rows, label, *, show_m_label):
    count = len(rows)
    margin = max(0.7, 0.018 * count)
    panel_label = rf"({label})\enspace $s={s},\ N={n}$"
    ax.text(0.035, 0.97, panel_label, transform=ax.transAxes, va="top", fontsize=8,
            bbox=dict(facecolor="white", edgecolor="none", pad=1), zorder=5)
    lower_limit = 0.0008 if s == 1 else 0.00235
    ax.set(yscale="log", ylim=(lower_limit, 2.8), xlim=(-margin, count - 1 + margin))
    ax.yaxis.set_major_locator(FixedLocator([0.01, 0.1, 1]))
    ax.yaxis.set_major_formatter(LogFormatterMathtext())
    ax.yaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_minor_locator(NullLocator())
    ax.tick_params(length=2.5, top=False, right=False)
    ax.grid(axis="y", color="#d9dce0", lw=0.5)
    ax.set_axisbelow(True)

    if s > 1:
        split = next(row["sector_index"] - 0.5 for row in rows if row["sector_type"] == "mixed_sign")
        ax.axvspan(split, count - 1 + margin, color="#edf6f0", lw=0, zorder=0)
        ax.axvline(split, color="#a4beac", lw=0.7, zorder=1)
        ax.text((split + count - 1 + margin) / 2, 1.025,
                "mixed signs",
                transform=ax.get_xaxis_transform(), color=STYLES["mixed_sign"][0],
                ha="center", va="bottom", fontsize=7)
        up_type = (row for row in rows if row["sector_index"] < split)
        for m, group in groupby(up_type, key=lambda row: row["charge_l1"]):
            indices = [row["sector_index"] for row in group]
            if m:
                ax.axvline(indices[0] - 0.5, color="#d9dce0", lw=0.5, zorder=0)
            center = (indices[0] + indices[-1]) / 2
            if m == 0 and show_m_label:
                ax.annotate(r"$m=0$", (center, 1.025), xycoords=ax.get_xaxis_transform(),
                            xytext=(-1 if s == 3 else 0.5, 0), textcoords="offset points",
                            ha="right", va="bottom",
                            fontsize=7, color=MINIMUM, annotation_clip=False)
            elif show_m_label or m == 0 or len(indices) >= 0.05 * count:
                ax.text(center, 1.025, str(m),
                        transform=ax.get_xaxis_transform(), color=MINIMUM,
                        ha="center", va="bottom", fontsize=6 if show_m_label and s == 3 and m < 3 else 7)
        necklace_gap = 2 * math.sin(math.pi / (n * (n - 1))) ** 2
        ax.axhline(necklace_gap, color="#303030", linestyle="--", lw=0.85, zorder=2)

    marker_size = 4.4 if s == 1 else 3.9
    width_scale = min(1.0, 124 / (count * marker_size))
    for sector_type, (color, shape, _) in STYLES.items():
        points = [(row["sector_index"], row["energy"]) for row in rows
                  if row["sector_type"] == sector_type]
        if points:
            x, y = zip(*points)
            marker = MarkerStyle(shape).transformed(Affine2D().scale(width_scale, 1))
            ax.plot(x, y, marker=marker, ls="none", color=color, ms=marker_size, mew=0, zorder=3)

    minimum = min(row["energy"] for row in rows)
    indices = [row["sector_index"] for row in rows
               if math.isclose(row["energy"], minimum, rel_tol=1e-9)]
    span = count - 1 + 2 * margin
    x_pad = min(0.49, 1.2 * min(0.46, span * (0.5 * marker_size * width_scale + 1.0) / 170))
    y_factor = 1.22
    for _, group in groupby(enumerate(indices), key=lambda item: item[1] - item[0]):
        run = [index for _, index in group]
        ax.add_patch(Rectangle((run[0] - x_pad, minimum / y_factor),
                               run[-1] - run[0] + 2 * x_pad, minimum * (y_factor - 1 / y_factor),
                               fill=False, edgecolor=GLOBAL_GAP, lw=0.95, zorder=4))
    step = 1 if s == 1 else next(step for step in (2, 5, 10, 20) if count <= 8 * step)
    ax.set_xticks(range(0, count, step))


def main():
    plt.style.use("science")
    plt.rcParams.update({"font.size": 9, "text.usetex": True, "savefig.bbox": None,
                         "xtick.labelsize": 7, "ytick.labelsize": 8})
    fig, axes = plt.subplots(3, 3, figsize=(510 / 72, 365 / 72),
                             sharey="row", layout="constrained")
    for row, (s, lengths) in enumerate(PANELS.items()):
        for col, n in enumerate(lengths):
            draw_panel(axes[row, col], s, n, panel_rows(s, n),
                       ascii_lowercase[3 * row + col], show_m_label=(col == 0))

    handles = [Line2D([], [], marker=shape, color=color, ls="none", ms=4.5, label=label)
               for color, shape, label in STYLES.values()]
    reference = Line2D([], [], color="#303030", linestyle="--", lw=1.1,
                       label="full-period necklace gap\n" r"($m=N-1$)")
    minimum = Rectangle((0, 0), 1, 1, fill=False, edgecolor=GLOBAL_GAP, lw=0.95,
                        label="global gap")
    labels = [handle.get_label()[0].lower() + handle.get_label()[1:] for handle in handles]
    panel_a, panel_b = axes[0, :2]
    legend_style = dict(loc="lower left", frameon=True, facecolor="white",
                        edgecolor="none", framealpha=1, fontsize=8,
                        handlelength=1.5, handletextpad=0.5, labelspacing=0.22)
    nonnegative_legend = panel_a.legend(handles=handles[:2], labels=labels[:2],
                                       bbox_to_anchor=(0, 0.115), **legend_style)
    panel_a.add_artist(nonnegative_legend)
    panel_a.legend(handles=[handles[2], minimum], labels=[labels[2], minimum.get_label()],
                   ncols=2, columnspacing=1.25, **legend_style)
    panel_b.legend(handles=[reference], **legend_style)
    fig.supylabel(r"lowest positive energy $\Delta(\mathbf{Q})$", fontsize=10)
    fig.supxlabel(r"inequivalent charge sector index $i$ (nonnegative first, then mixed signs)",
                  fontsize=10)
    figure = ROOT / "figures" / "motzkin_pbc_gap_grid_with_mixed_sign_3x3"
    fig.savefig(figure.with_suffix(".pdf"))
    fig.savefig(figure.with_suffix(".png"), dpi=250)
    plt.close(fig)
    print(f"Saved {figure.with_suffix('.pdf')}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Recreate Figure 3 from the archived charge-resolved GSD tables."""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scienceplots  # noqa: F401
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch, Rectangle

from read_table import read_table


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DEFAULT = ROOT / "figures/motzkin_pbc_s2_s3_gsd_2x3.pdf"


def box_style(charge: tuple[int, ...], length: int) -> dict:
    unmatched = sum(abs(value) for value in charge)
    if unmatched == 0:
        return dict(edgecolor="#d99b00", linewidth=1.15, linestyle="solid")
    if unmatched == length:
        return dict(edgecolor="black", linewidth=0.7, linestyle="dashed")
    return dict(edgecolor="black", linewidth=0.7, linestyle="solid", alpha=0.75)


def read_data(spin: int, length: int) -> dict[tuple[int, ...], tuple[int, int]]:
    path = ROOT / "ed_gsd" / f"s{spin}" / f"gsd_s_{spin}_N_{length}.dat"
    charge_columns = [f"Q{i}" for i in range(1, spin + 1)]
    result = {}
    for row in read_table(path):
        charge = tuple(int(row[name]) for name in charge_columns)
        result[charge] = (int(row["ed_gsd"]), int(row["formula_gsd"]))
    return result


def draw_panel(ax, data, spin: int, length: int,
               cmap, norm, color_index, q3: int | None = None) -> None:
    side = 2 * length + 1
    observed = np.full((side, side), -1, dtype=int)
    formula = np.zeros((side, side), dtype=int)
    for charge, (ed, prediction) in data.items():
        if spin == 3 and charge[2] != q3:
            continue
        q1, q2 = charge[:2]
        observed[q2 + length, q1 + length] = ed
        formula[q2 + length, q1 + length] = prediction

    ax.set_facecolor("#e9e9e9")
    extent = (-length - 0.5, length + 0.5, -length - 0.5, length + 0.5)
    zero_cells = np.ma.masked_where(observed != 0, np.zeros_like(observed))
    ax.imshow(zero_cells, origin="lower", interpolation="none",
              cmap=ListedColormap(["white"]), vmin=0, vmax=1, extent=extent)
    indexed = np.zeros_like(observed)
    for value, color_id in color_index.items():
        indexed[formula == value] = color_id
    positive = np.ma.masked_where(observed <= 0, indexed)
    ax.imshow(positive, origin="lower", interpolation="none", cmap=cmap,
              norm=norm, extent=extent)

    for (row, col), ed in np.ndenumerate(observed):
        if ed <= 0:
            continue
        q1, q2 = col - length, row - length
        charge = (q1, q2) if spin == 2 else (q1, q2, q3)
        pred = formula[row, col]
        rgba = cmap(norm(color_index[pred]))
        luminance = 0.2126 * rgba[0] + 0.7152 * rgba[1] + 0.0722 * rgba[2]
        ax.text(q1, q2, str(ed), ha="center", va="center", fontsize=4.7,
                color="black" if luminance > 0.57 else "white", fontweight="bold")
        ax.add_patch(Rectangle(
            (q1 - 0.46, q2 - 0.46), 0.92, 0.92, fill=False, zorder=4,
            **box_style(charge, length),
        ))

    ax.set_xlim(-length - 0.5, length + 0.5)
    ax.set_ylim(-length - 0.5, length + 0.5)
    ax.set_aspect("equal")
    ax.set_box_aspect(1)
    ticks = [charge for charge in range(-length, length + 1) if charge % 2 == 0]
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.minorticks_off()
    ax.tick_params(top=False, right=False)
    ax.set_xlabel(r"$Q^{(1)}$")
    ax.set_ylabel(r"$Q^{(2)}$")
    if spin == 2:
        gsd = sum(ed for ed, _ in data.values())
        ax.set_title(rf"$s=2,\ N={length}$ (GSD $={gsd}$)")
    else:
        q3_label = f"{q3:+d}" if q3 else "0"
        ax.set_title(rf"$s=3,\ N={length},\ Q^{{(3)}}={q3_label}$")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT_DEFAULT)
    args = parser.parse_args()

    s2_data = [read_data(2, length) for length in (4, 5, 6)]
    s3_data = read_data(3, 5)
    visible = {prediction for dataset in s2_data
               for _ed, prediction in dataset.values() if prediction > 0}
    visible.update(prediction for charge, (_ed, prediction) in s3_data.items()
                   if charge[2] in (-1, 0, 1) and prediction > 0)
    values = sorted(visible)
    colors = plt.colormaps["coolwarm"](np.linspace(0.03, 0.97, len(values)))
    cmap = ListedColormap(colors)
    color_index = {value: index for index, value in enumerate(values)}
    boundaries = np.arange(-0.5, len(values) + 0.5, 1)
    norm = BoundaryNorm(boundaries, cmap.N)

    plt.style.use("science")
    plt.rcParams.update({"font.size": 7, "axes.titlesize": 7.5,
                         "axes.labelsize": 7, "xtick.labelsize": 6,
                         "ytick.labelsize": 6, "savefig.bbox": None})
    pt = 1 / 72
    fig = plt.figure(figsize=(510 * pt, 325 * pt), layout="constrained")
    grid = fig.add_gridspec(2, 4, width_ratios=[1, 1, 1, 0.055],
                            hspace=0.02, wspace=0.08)
    axes = np.array([[fig.add_subplot(grid[row, col]) for col in range(3)]
                     for row in range(2)])
    colorbar_ax = fig.add_subplot(grid[:, 3])

    for col, length in enumerate((4, 5, 6)):
        draw_panel(axes[0, col], s2_data[col], 2, length,
                   cmap, norm, color_index)
    for col, q3 in enumerate((-1, 0, 1)):
        draw_panel(axes[1, col], s3_data, 3, 5,
                   cmap, norm, color_index, q3)
    for index, ax in enumerate(axes.flat):
        ax.text(0.025, 0.975, f"({chr(ord('a') + index)})",
                transform=ax.transAxes, ha="left", va="top", fontsize=7.2,
                fontweight="bold", color="black")

    colorbar_ax.set_axis_off()
    inset = colorbar_ax.inset_axes((0, 0.06, 1, 0.88))
    colorbar = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap),
                           cax=inset, boundaries=boundaries,
                           ticks=np.arange(len(values)), spacing="uniform")
    colorbar.ax.set_yticklabels([str(value) for value in values])
    colorbar.set_label("GSD (color: formula; number: ED)", fontsize=6)
    colorbar.ax.minorticks_off()
    colorbar.ax.tick_params(labelsize=5.5)
    axes[1, 0].legend(
        [Patch(facecolor="white", edgecolor="#d99b00", linewidth=1.15),
         Patch(facecolor="white", edgecolor="black", linewidth=0.7, linestyle="solid", alpha=0.75),
         Patch(facecolor="white", edgecolor="black", linewidth=0.7, linestyle="dashed")],
        [r"Balanced ($m=0$)", r"Necklace ($1\leq m<N$)", r"Max. unbalanced ($m=N$)"],
        loc="upper right", ncol=1, frameon=False, fontsize=5.5,
        handlelength=1.0, handletextpad=0.5, labelspacing=0.45,
        borderaxespad=0.5,
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output)
    if args.output.suffix.lower() == ".pdf":
        fig.savefig(args.output.with_suffix(".png"), dpi=300)
    plt.close(fig)
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()

# Data for the article MacMahon necklaces meet Motzkin spin chains

## Authors and affiliations

- **Adishree Srinivasan**<br>
  Department of Physics, Indian Institute of Science Education and Research, Bhopal, Madhya Pradesh 462066, India.<br>
  Institute of Mathematical Sciences, CIT Campus, Chennai 600113, India.
- **Ritajit Kundu**<br>
  Institute of Mathematical Sciences, CIT Campus, Chennai 600113, India.<br>
  Department of Physics, Indiana University, Bloomington, Indiana 47405, USA.<br>
  Quantum Science and Engineering Center, Indiana University, Bloomington, Indiana 47405, USA.
- **Ajit C. Balram**<br>
  Institute of Mathematical Sciences, CIT Campus, Chennai 600113, India.<br>
  Homi Bhabha National Institute, Training School Complex, Anushaktinagar, Mumbai 400094, India.

## Data and figures

| Figure | Folder | Contents |
| --- | --- | --- |
| 3 | [ed_gsd/](ed_gsd/) | Exact diagonalization counts (`ed_gsd`) and formula counts (`formula_gsd`) by charge sector. `s=2` at `N=4,5,6` and `s=3` at `N=5`. ED counts use `|E| < 1e-9`. |
| 4 | [charge_sector_energies/](charge_sector_energies/) | First positive eigenvalue by inequivalent charge sector. One table per panel, grouped by `s`. |
| 5 | [finite_size_scaling/](finite_size_scaling/) | Balanced gaps, mixed-sign sector minima, and gaps of selected necklace blocks. |

All numerical data use periodic boundaries. `N` is the number of sites, `s` is the spin and number of colors, and `Qc` counts up-steps minus down-steps of color `c`. The `.dat` tables have a `#` header, tab-separated columns padded for alignment, and energies in scientific notation with six decimal places.

- **Figure 4.** `sector_index` is the zero-based plot index. Sorted charge vectors give one representative per color-permutation and charge-reversal class. Nonnegative sectors come first, followed by mixed-sign sectors. Each group is ordered by `charge_l1` (the sum of absolute charges), then by the charge vector. `zero_modes` counts zero-energy states where available.
- **Figure 5.** [Balanced](finite_size_scaling/balanced/) uses all-zero charge. [Mixed-sign](finite_size_scaling/mixed_sign/) contains one sector minimum per `N`, for charges `(-1,1)` and `(-1,0,1)`. [Necklace](finite_size_scaling/necklace/) contains the shared one-flat-step series and the `d=2,3,4` series, where `flat-steps` gives `d=N-m` for the reduced necklace.

## Recreate the figures

From this directory, use Python 3.12 and LaTeX with `latex`, `dvipng`, and `bm`.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p figures
python scripts/plot_fig3_gsd.py
python scripts/plot_fig4_mixed_sign_gaps.py
python scripts/plot_gap_scaling_three_panel.py
```

The scripts write PDFs and PNGs to `figures/`. The Figure 5 script fits the balanced `s=1` series through `N=22` by default. To include the two extra points through `N=24` specified in the caption, run:

```bash
python scripts/plot_gap_scaling_three_panel.py --include-s1-extension
```

# Motzkin data package

This directory is the standalone figure-data package for *MacMahon necklaces meet Motzkin spin chains*. The [README](README.md) documents the datasets, their provenance, and the reproduction commands.

## Layout

- `ed_gsd/s2/` and `ed_gsd/s3/` contain the charge-resolved ground-state counts for Figure 3.
- `charge_sector_energies/s1/`, `s2/`, and `s3/` contain the first positive energies for Figure 4, one table per panel.
- `finite_size_scaling/` contains the balanced, mixed-sign, and necklace series for Figure 5.
- `scripts/` reads the packaged tables and writes plots to `figures/`. Keep the package usable without the manuscript checkout or the diagonalization code. Preserve the two original illustration PDFs in `figures/`.

## Data conventions

- Use `N` for chain length and `s` for the number of colors. Use `flat-steps` for `N-m` in the necklace tables.
- Store data in `.dat` files with a `#` header, one tab between fields, and space padding to align columns. Use six digits after the decimal point in scientific notation for energies and ratios. Keep charges, counts, and indices as integers.
- Keep dimension columns and solver diagnostics out of the release tables. The Figure 4 script derives marker categories from the charges.
- Each mixed-sign scaling table contains one sector minimum per `N`. Take the minimum over the allowed unmatched-step counts before exporting the table.

## Verification

After changing a table or its reader, regenerate the affected figure using the matching script in the README. Check that the plotted panel, charge sector, and system-size range match the intended data.

Figure 5 defaults to the saved manuscript plot, whose balanced `s=1` fit ends at `N=22`. The `--include-s1-extension` option uses the two extra points through `N=24` and writes a separate plot.

# Tor Measurement Analysis

Research artifacts accompanying **An Empirical Measurement and Analysis of Circuit Construction in the Live Tor Network**.

[Research preprint (DOI)](https://doi.org/10.22541/au.176193738.82435320/v1)

## Research overview

This project investigates how Tor selects relays when constructing circuits, with an emphasis on the relationship between advertised bandwidth weights and observed relay selections. The original repository documentation reports 88,121 circuits collected across three measurement environments over four weeks in 2025. The public artifacts contain aggregated observations rather than the original circuit event logs.

The research examines:

* Structural concentration of relay selections.
* Differences between guard, middle and exit positions.
* The relationship between bandwidth weights and selection frequency.
* Inequality in observed selections using Lorenz curves and Gini coefficients.

## Repository contents

| Artifact | Purpose |
| :--- | :--- |
| `tor0datset.xlsx` | Aggregated measurements from environment DS0 |
| `tor1dataset.xlsx` | Aggregated measurements from environment DS1 |
| `tor2dataset.xlsx` | Aggregated measurements from environment DS2 |
| `strcent.py` | Original concentration analysis and Lorenz curve script |
| `timetor.py` | Original Tor control port measurement script |
| `tor_requests.py` | Original traffic generation script |
| `reproduce.py` | Supplemental offline concentration analysis |
| `requirements-analysis.txt` | Dependencies for the supplemental analysis |
| `tests/test_reproduce.py` | Synthetic workbook and mathematical regression tests |

## Reproduce the offline analysis

The supplemental workflow analyzes local Excel workbooks. It requires no connection to the Tor network, no control port and no live traffic generation.

From the repository directory:

```bash
python -m venv .venv
python -m pip install -r requirements-analysis.txt
python reproduce.py --output metrics.csv
python -m unittest discover -s tests -v
```

Activate the virtual environment after creating it, or use its Python executable for the remaining commands. The default input filenames match the three workbooks in this repository. To analyze a particular workbook:

```bash
python reproduce.py tor0datset.xlsx --output ds0_metrics.csv
```

The output contains one row per workbook and relay role, including observed row count, excluded row count, total selections, Gini coefficient, and the share of selections attributed to the top 1%, 5%, 10% and 20% of observations ranked by bandwidth weight. Shares are fractions from 0 to 1. Percentile group sizes are rounded up; ties retain workbook order.

The supplemental implementation uses the finite sample Gini formula for nonnegative counts with positive total. The original Lorenz script omits the origin from its cumulative curve and uses a different integration grid; its results are therefore not assumed to match this supplemental calculation. The original scripts and dataset remain unchanged. Regression tests cover the formula, input schema and an artificial Excel workbook. The supplemental workflow has not yet been validated against the three published workbooks.

## Dataset and interpretation

The original analysis script expects a worksheet with these columns after pandas resolves repeated count headers:

| Relay role | Fingerprint | Count | Weight |
| :--- | :--- | :--- | :--- |
| Guard | `guard_fingerprint` | `count` | `guard_weight` |
| Middle | `middle_fingerprint` | `count.1` | `middle_weight` |
| Exit | `exit_fingerprint` | `count.2` | `exit_weight` |

The supplemental analysis excludes rows with missing fingerprints, invalid numeric values, nonpositive counts or nonpositive weights. It reports observed rows rather than asserting that masked identifiers uniquely identify relays. It computes concentration among valid observed rows, not across every eligible relay in the Tor network. No attempt is made to reconstruct relay identities or combine observations across workbooks.

The original measurement script listens for local `BUILT` circuit events and records information for the first three positions in paths of at least three relays. The position labels follow the original analysis convention; the script does not independently filter every circuit purpose.

## Research ethics and data availability

The original study documentation states that measurements used nonexit relays, public relay metadata and no decrypted user application data. The published aggregates mask and obscure relay fingerprints and omit IP addresses. Original circuit event logs are not included. The offline workflow reads only the published workbooks and reports aggregate metrics.

## Citation

If you use these research artifacts, please cite:

**An Empirical Measurement and Analysis of Circuit Construction in the Live Tor Network.** DOI: [10.22541/au.176193738.82435320/v1](https://doi.org/10.22541/au.176193738.82435320/v1).

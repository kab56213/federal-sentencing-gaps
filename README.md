# Federal Sentencing Disparities

**Where You're Sentenced Matters | Kwame Amponsem Bremang | Applied Researcher, Beakr | December 2026**

[![Source checks](https://github.com/kab56213/federal-sentencing-gaps/actions/workflows/checks.yml/badge.svg)](https://github.com/kab56213/federal-sentencing-gaps/actions/workflows/checks.yml)

An observational analysis of geographic and demographic differences in federal sentencing using FY2025 U.S. Sentencing Commission data.

[Full research report](report/REPORT.md) · [Archived results](results/README.md) · [Methodology notes](report/METHODOLOGY_NOTES.md)

## Research highlights

| Reported metric | Result |
|---|---:|
| Eligible sentencing records | 64,736 |
| Federal districts | 94 |
| Adjusted district 90th/10th percentile ratio | 1.887× |
| Drug trafficking district ratio | 2.110× |
| Weighted district-level R² from both reduction rates | 85.3% |
| Black vs White adjusted association (95% CI) | +13.7% (9.5–18.0%) |

Ratios are based on the modeled log(1 + sentence months) outcome. Reduction rates are jointly associated with district effects; these findings do not establish causation or individual discrimination.

![District effects and reduction rates](results/district_effects_chart.svg)

## Analytical workflow

```mermaid
flowchart TD
 A[USSC FY2025 public data] --> B[Extract 37 variables]
 B --> C[Eligibility and coding]
 C --> D[Legal controls and district fixed effects]
 D --> E[Empirical Bayes shrinkage]
 D --> F[Demographic models and clustered intervals]
 E --> G[District reduction rate comparisons]
 F --> H[Aggregate results and report]
 G --> H
```

## Repository guide

| File | Purpose |
|---|---|
| [extract_data.py](code/extract_data.py) | Download public data and select 37 columns |
| [analyze_sentencing.py](code/analyze_sentencing.py) | Statistical analysis |
| [sentencing_results.json](results/sentencing_results.json) | Archived headline metrics |
| [district_effects.csv](results/district_effects.csv) | All district-level estimates |
| [district_effects_drug_trafficking.csv](results/district_effects_drug_trafficking.csv) | Drug trafficking subgroup estimates |
| [REPORT.md](report/REPORT.md) | Full original report, with publication notes |

## Reproduce locally

From the repository root, using Python 3.10+:

```bash
python -m pip install -r requirements.txt
python code/extract_data.py
python code/analyze_sentencing.py
```

The extraction script downloads and processes the public source archive. Individual sentencing records are not redistributed here. The full analysis has not been independently rerun for this publication; the archived results are supplied by the author.

## Sources

- [USSC Commission Datafiles](https://www.ussc.gov/research/datafiles/commission-datafiles)
- [USSC 2023 Demographic Differences in Federal Sentencing](https://www.ussc.gov/research/research-reports/2023-demographic-differences-federal-sentencing)

## Limitations

The dataset lacks judge identity, evidence strength and detailed plea terms. The study covers one fiscal year and is observational. The reported R² for reduction rates is a descriptive district-level relationship, not a causal decomposition. See the [methodology notes](report/METHODOLOGY_NOTES.md).

**Tools:** Python, pandas, NumPy, statsmodels.

[Author portfolio](https://github.com/kab56213) · [Medicare Billing Anomaly Analysis](https://github.com/kab56213/medicare-billing-analysis)

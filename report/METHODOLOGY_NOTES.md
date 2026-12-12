# Interpretation and reproducibility

- The outcome is log(1 + sentence months). Exponentiated differences are ratios of the modeled transformed outcome, not exact arithmetic mean sentence-length ratios.
- The 85.3% weighted district-level R² is for both government-sponsored and other below-range reduction rates together. These are descriptive associations, not causal estimates of prosecutor or judge contributions.
- Guideline cells, legal covariates and district effects do not capture all case details. Judge identity is unavailable; demographic differences are not proof of discrimination.
- The district-effects function uses approximate standard errors relative to a reference district and a method-of-moments shrinkage rule. The uncertainty of the centered reference effect is not fully propagated.
- Models may omit additional rows due to missing covariates. The reported analysis count is the initial eligible sample, not necessarily every regression's effective N.
- Confirm coding against the FY2025 documentation before extending the analysis. The original report links the FY1999–FY2023 codebook.
- The public visualization was recreated from the supplied district CSV using an unweighted descriptive trend line. The original PNG is not included.
- Source checks verify syntax and JSON parsing, not statistical validity or full reproduction.

# Where You're Sentenced Matters: District Gaps in Federal Sentencing

Dec 11, 2026 · @kwame

## Summary

Two people convicted of the same federal crime, with the same guideline range, can get very different sentences depending on which of the 94 federal districts handles the case. Most of that gap comes from how often prosecutors agree to cut sentences, not from judges. Analyzing all 64,736 FY2025 federal sentences with a valid guideline range:

- **The guidelines do most of the work.** The guideline cell (offense level × criminal history) explains 69% of the variation in sentence length; adding offense type, mandatory minimums and enhancements brings it to 72%.
- **District still matters a lot for an individual.** For the same case, a defendant in a 90th-percentile district gets a sentence about 1.9× as long as in a 10th-percentile district. For drug trafficking alone, the gap is 2.1×.
- **Prosecutors drive most of the gap.** A district's rate of government-sponsored reductions (cooperation deals, fast-track programs, agreed variances) explains most of its effect: the two reduction rates together account for 85% of the differences between districts. Government-sponsored reductions range from 11% of cases in a 10th-percentile district to 49% in a 90th-percentile one.
- **Demographic gaps remain after controls.** Within the same district and with the same legal factors, sentences for Black defendants average 14% longer than for White defendants, Hispanic 10% longer and non-citizen 27% longer, while women's are 23% shorter. Part of the Black–White gap runs through prosecutor-sponsored reductions, which Black defendants receive 4.7 percentage points less often.
- **Going to trial costs about 25%** more prison time than pleading guilty to a comparable case.

## Data

The analysis uses the US Sentencing Commission's [FY2025 Individual Offender Datafile](https://www.ussc.gov/research/datafiles/commission-datafiles) (October 2024 – September 2025), the newest release. It holds 66,662 federal felony and Class A misdemeanor sentencings and about 22,000 variables; 37 were kept. One row is one sentencing of one person.

The file identifies the district but never the judge: the Commission removes judge identity on purpose. Codes follow the Commission's [variable codebook](https://www.ussc.gov/sites/default/files/pdf/research-and-publications/datafiles/USSC_Public_Release_Codebook_FY99_FY23.pdf).

| Field | Meaning |
| --- | --- |
| SENSPCAP | Sentence in months, probation counted as 0, capped at 470 |
| GLMIN, GLMAX | Guideline range after statutory minimums and maximums |
| XFOLSOR, XCRHISSR | Final offense level (1–43) and criminal history category (I–VI) |
| SENTRNGE | Where the sentence fell: within range, above, or below and why |
| DISTRICT | One of 94 federal districts |
| OFFGUIDE | Primary offense type (30 groups) |
| STATMIN, SAFE, WEAPON, CAROFFAP, ACCAP, IS924C | Mandatory minimum, safety valve, weapon, career offender, armed career criminal, §924(c) |
| NEWRACE, MONSEX, NEWCIT, AGE | Race/ethnicity, sex, citizenship, age |

The analysis keeps 64,736 cases (97%) with a known guideline range that is not life, a known sentence and a known reason for where the sentence fell.

## Method

1. **Outcome.** Log of (1 + sentence in months), so a 10% difference means the same thing for a 12-month and a 120-month sentence, and probation (0 months) is kept.
2. **Legal controls.** A fixed effect for every guideline cell (each offense level × criminal history combination), offense type, the mandatory minimum, safety valve, weapon, career offender, armed career criminal, §924(c) and number of counts, plus trial vs plea.
3. **District effects.** Each district gets its own effect on top of the legal controls. To keep small districts from showing extreme values by chance, effects are shrunk toward the national average in proportion to their uncertainty (empirical Bayes). Results are shown as the percent difference from the case-weighted national average for an otherwise identical case.
4. **Who drives it.** Below-range sentences are split by who asked for them. *Prosecutor-sponsored*: substantial assistance (5K1.1), early disposition or fast-track (5K3.1), other government motions and government-sponsored variances. *Judge-initiated*: downward departures and below-range variances without a government motion.
5. **Demographic gaps.** The same model plus race, sex, citizenship and age, with district fixed effects and standard errors clustered by district.

The code is in `analyze_sentencing.py`.

## How much the guidelines explain

The guideline range explains most of a sentence, but about a quarter of the variation is left over. Only 52% of sentences fall within the guideline range; the rest are mostly below it.

| Factors in the model | Share of variation in sentence explained (R²) |
| --- | --- |
| Guideline cell only | 68.6% |
| + offense type, mandatory minimums, enhancements | 71.8% |
| + trial vs plea | 71.8% |
| + district | 74.4% |

| Where the sentence fell | Share of cases |
| --- | --- |
| Within the guideline range | 51.7% |
| Below: judge's variance (no government motion) | 17.1% |
| Below: government-sponsored variance | 9.5% |
| Below: substantial assistance (cooperation, 5K1.1) | 8.1% |
| Below: early disposition / fast-track (5K3.1) | 6.2% |
| Above-range variance | 4.4% |
| Below: judge's downward departure | 1.4% |
| Below: other government-sponsored departure | 1.3% |
| Upward departure | 0.4% |

District adds 2.6 points of R² overall. That sounds small, but it is a large effect for the individual defendant, as the next section shows.

## District gaps for the same case

For an otherwise identical case, sentences run from about 35% below the national average in a 10th-percentile district to 22% above it in a 90th-percentile district, a 1.9× gap. At the extremes, Northern California sentences the same case about 60% below average and West Texas about 50% above. For drug trafficking alone (15,788 cases), the 90th-to-10th-percentile gap is 2.1×.

![District effects vs prosecutor-sponsored reductions](../results/district_effects_chart.svg)

The districts that sentence shortest are those where prosecutors most often move for a sentence below the range (correlation −0.68). In West Texas, 3% of cases get a prosecutor-sponsored reduction; in Southern California, 68%. Virginia's two districts sit on either side of average: Eastern Virginia +3%, Western Virginia −20%. Full district results are in `district_effects.csv`.

## Who drives the gap: prosecutors more than judges

Most of the difference between districts traces to how often prosecutors ask for a lower sentence. Two numbers per district, the share of prosecutor-sponsored reductions and the share of judge-initiated ones, explain 85% of the variation in district effects (case-weighted).

| Measure | Correlation with district effect |
| --- | --- |
| Share of prosecutor-sponsored reductions | −0.68 |
| Share of judge-initiated reductions | −0.28 |

| Share of a district's cases | 10th-percentile district | Median district | 90th-percentile district |
| --- | --- | --- | --- |
| Prosecutor-sponsored reduction | 11% | 26% | 49% |
| Judge-initiated reduction | 10% | 24% | 39% |
| Substantial assistance (cooperation) | 4% | 11% | 21% |
| Within the guideline range | 24% | 43% | 65% |

Removing every prosecutor-sponsored case and re-estimating, the 90th-to-10th-percentile district gap falls from 1.9× to 1.6×. So prosecutor policy accounts for a large share of the gap, but judges' own variances leave a sizable difference too.

Fast-track programs explain the border districts: Southern California (48% of cases) and Arizona (41%) use early-disposition deals heavily, mostly in immigration cases, and sentence below average. Western Texas, also a border district with heavy immigration caseloads, almost never uses them (0.1%) and sentences 50% above average for the same case.

## Demographic gaps after controls

Even within the same district and with the same guideline cell, offense, mandatory minimum and enhancements, sentences differ by race, sex and citizenship. These are associations, not proof of bias: the data lacks factors such as the strength of evidence and details of plea agreements.

| Group | Sentence difference, same case and district (95% CI) | After also controlling how the sentence was reduced (95% CI) | Gap in prosecutor-sponsored reductions, percentage points (95% CI) |
| --- | --- | --- | --- |
| Black vs White | +13.7% (+9.5 to +18.0) | +9.9% (+6.6 to +13.3) | −4.7 (−6.2 to −3.1) |
| Hispanic vs White | +9.8% (+4.4 to +15.5) | +8.1% (+3.6 to +12.7) | −2.2 (−3.7 to −0.6) |
| Other race vs White | +2.2% (−3.6 to +8.5) | +1.5% (−4.0 to +7.3) | −1.7 (−4.3 to +0.9) |
| Female vs male | −23.4% (−27.7 to −18.9) | −17.2% (−20.8 to −13.3) | +5.7 (+3.7 to +7.8) |
| Non-citizen vs citizen | +27.2% (+16.5 to +38.8) | +24.8% (+14.9 to +35.5) | −2.2 (−5.2 to +0.8) |

About a quarter of the Black–White gap (13.7% down to 9.9%) runs through how the sentence was reduced: Black defendants receive prosecutor-sponsored reductions 4.7 percentage points less often than comparable White defendants. Judge-initiated reductions show no significant race gap. Women receive more prosecutor-sponsored reductions and shorter sentences. Going to trial instead of pleading adds about 25% (95% CI 19–32%) for a comparable case.

These gaps match the Sentencing Commission's own [2023 Demographic Differences report](https://www.ussc.gov/research/research-reports/2023-demographic-differences-federal-sentencing), which found Black males received sentences 13.4% longer and Hispanic males 11.2% longer than White males for fiscal years 2017–2021, using a different model. This analysis adds newer data and the split between prosecutor-sponsored and judge-initiated reductions.

## Limitations and next steps

- **No judge identity.** The Commission removes it, so judge effects are folded into district effects. JUSTFAIR links judges for 2001–2018 and would allow a judge-level study.
- **Missing case facts.** Evidence strength, cooperation details and plea terms are not in the data, so demographic gaps are associations, not proof of bias.
- **Charging happens upstream.** The guideline range itself reflects what prosecutors charged. District gaps in charging (for example, whether a mandatory minimum is charged) are counted as legal controls here, which understates prosecutors' role.
- **One year.** FY2025 only; districts' policies change, especially fast-track programs.
- **Probation counted as zero months.** Log(1 + months) keeps those cases but treats all non-prison sentences alike.

Next: (1) add FY2019–FY2024 to track district gaps over time, (2) separate immigration and drug cases, where fast-track and cooperation matter most, (3) build an interactive district dashboard, (4) use JUSTFAIR to estimate judge effects.

**Publication note:** The linked visualization is recreated from the archived district-level CSV. See [methodology notes](METHODOLOGY_NOTES.md) for qualifications concerning the transformed outcome and causal interpretation.

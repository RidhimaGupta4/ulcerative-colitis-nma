# Data

## `arm_level_bio_naive_induction_remission.csv`

One row per trial arm (39 rows, 18 trials, 12 treatments).

| column | meaning |
|---|---|
| `study` | trial name as printed in the source appendix |
| `arm` | treatment and dose code used in the source appendix (PBO = placebo) |
| `n_randomised` | patients in the arm used as the denominator for clinical remission |
| `n_remission` | patients in clinical remission at the end of induction |

Treatment codes: ADA160/80 adalimumab 160/80 mg; FIL100 and FIL200 filgotinib
100 and 200 mg; GOL200/100 golimumab 200/100 mg; INF5 and INF10 infliximab 5 and
10 mg/kg; OZA0.92 ozanimod 0.92 mg; TOF10 tofacitinib 10 mg; UPA45 upadacitinib
45 mg; UST6 ustekinumab 6 mg/kg; VED300 vedolizumab 300 mg.

**Source.** Supplementary material to Panaccione et al., *Crohn's & Colitis 360*
2023;5(2):otad009 (doi:10.1093/crocol/otad009): the appendix table of
efficacy data for biologic-naive induction (clinical remission rows). The counts
were transcribed programmatically from the supplementary Word file into tidy form.
They have **not** been checked against the original trial publications.

**Checks applied** (also enforced at the top of `R/run_nma.R`): all values are
numeric; events never exceed patients; every trial contains a placebo arm; no
trial lists the same arm twice; no zero-event arms in this population.

**Licence.** Not confirmed. The paper is © The Author(s) 2023, published by Oxford
University Press on behalf of the Crohn's & Colitis Foundation. Check the
publisher's terms before redistributing. To re-create the file, download the
supplementary appendix from the paper's page and copy the clinical-remission
counts for the biologic-naive induction population.

## `published_odds_ratios_vs_placebo.csv`

Odds ratios (and 95% credible intervals) for clinical remission versus placebo,
random-effects model, biologic-naive induction, as shown in the league-table
figure of the same appendix. They were **read by eye from an image** and are used
only to compare with this reproduction.

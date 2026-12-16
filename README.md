# Bayesian network meta-analysis in BUGS/JAGS: reproducing a published ulcerative colitis analysis

**This is a reproduction of a published analysis, not original research.**
It re-fits the induction clinical-remission model for biologic-naive adults with
moderately to severely active ulcerative colitis (UC) from

> Panaccione R, Collins EB, Melmed GY, et al. Efficacy and safety of advanced
> therapies for moderately to severely active ulcerative colitis at induction and
> maintenance: an indirect treatment comparison using Bayesian network
> meta-analysis. *Crohn's & Colitis 360* 2023;5(2):otad009.
> doi:[10.1093/crocol/otad009](https://doi.org/10.1093/crocol/otad009)

using the trial-level data in that paper's supplementary appendix, models written
in the BUGS language and fitted in JAGS, and then checks the result against the
authors' published odds ratios.

The aim is to show a complete, checkable Bayesian evidence-synthesis workflow:
data checks, model specification, convergence diagnostics, model fit, a
sensitivity analysis, and an honest account of what the analysis cannot show.

[![Poster](poster/poster_preview.png)](poster/poster.pdf)

## At a glance

| | |
|---|---|
| **Question** | Do published odds ratios for clinical remission in biologic-naive ulcerative colitis come out of the trial counts, rebuilt from scratch? |
| **Data** | 18 randomised trials, 39 arms, 12 treatments including placebo |
| **Method** | Binomial-logit network meta-analysis, fixed and random effects, written in BUGS, fitted in JAGS from R |
| **Checks** | R-hat, effective sample size, trace plots, residual deviance, DIC, a prior sensitivity analysis, a frequentist cross-check |
| **Outcome** | All 11 odds ratios within 2.6% of the published values; convergence good (max R-hat 1.003) |
| **Reproducible** | Fixed seeds; a clean re-run reproduced the main results tables exactly (comparison, fit, convergence, heterogeneity) |
| **Limits** | Star-shaped network (no consistency check), data not verified against the original trial papers, industry involvement, published values read from a figure |

## Quick start

```bash
git clone <this repository> && cd ulcerative-colitis-nma
Rscript R/run_nma.R                      # about a minute; writes results/*.csv
python scripts/make_figures.py           # figures
python scripts/make_poster_figures.py    # poster-sized figures
```

Needs R (>= 4.2) with `rjags` and `coda` (JAGS >= 4.3 installed separately), and Python 3 with `pandas`, `numpy`, `matplotlib`. `netmeta` is optional (frequentist cross-check).

## What this project shows

- Writing and fitting network meta-analysis models directly in the BUGS language (`models/`), not through a wrapper package.
- A full Bayesian workflow: data checks, priors, convergence diagnostics, model fit, sensitivity analysis.
- Checking a result against a published source, and reporting the agreement and its limits plainly.
- Plain-English communication of the method and its uncertainty (`docs/plain_english_summary.md`, `poster/poster.pdf`).
- It does **not** show new findings, a clinical conclusion, or verification of the source data against the original trial reports (see Limitations).

## Result in one paragraph

Eighteen randomised trials (39 arms, 12 treatments including placebo) were
analysed. For all 11 active treatments the posterior median odds ratio for
clinical remission versus placebo from the random-effects model is within 2.6% of
the published value (see table), and the 95% credible-interval ends agree to
within about 6%. Convergence was good (maximum R-hat 1.003; minimum effective
sample size about 1,300), and fixed- and random-effects models fit about equally
well (DIC 70.5 vs 71.6). Because every trial includes a placebo arm the network
has no closed loops, so consistency between direct and indirect evidence could not
be checked.

| Treatment | This reproduction: OR (95% CrI) | Published: OR (95% CrI) |
|---|---|---|
| Upadacitinib 45 mg | 9.83 (3.97 to 27.44) | 9.59 (4.02 to 25.83) |
| Ozanimod 0.92 mg | 4.15 (1.59 to 11.70) | 4.11 (1.60 to 11.35) |
| Infliximab 5 mg/kg | 3.85 (2.36 to 6.29) | 3.91 (2.41 to 6.30) |
| Vedolizumab 300 mg | 3.27 (1.44 to 7.99) | 3.28 (1.44 to 7.92) |
| Golimumab 200/100 mg | 3.27 (1.31 to 8.47) | 3.23 (1.31 to 8.06) |
| Infliximab 10 mg/kg | 3.16 (1.70 to 6.07) | 3.20 (1.74 to 6.05) |
| Filgotinib 200 mg | 2.33 (0.93 to 5.97) | 2.32 (0.96 to 5.76) |
| Tofacitinib 10 mg | 2.27 (1.05 to 5.32) | 2.30 (1.07 to 5.27) |
| Ustekinumab 6 mg/kg | 2.08 (0.78 to 5.64) | 2.05 (0.80 to 5.45) |
| Adalimumab 160/80 mg | 1.77 (0.95 to 3.15) | 1.77 (0.97 to 3.14) |
| Filgotinib 100 mg | 1.46 (0.58 to 3.78) | 1.45 (0.60 to 3.66) |

CrI = credible interval. Published values were read by eye from the league-table
figure in the supplementary appendix and are accurate only to the digits shown
there. Source files: `results/comparison_with_published.csv`.

![Reproduction against the published estimates](figures/fig2_reproduction.png)

## More figures

**The evidence network.** Every trial includes placebo, so the network is a star:
line width is the number of trials and circle area the number of patients. This is
why consistency between direct and indirect evidence cannot be tested.

![Evidence network](figures/fig1_network.png)

**Sensitivity of the estimates.** Posterior medians from the fixed-effect model and
from the random-effects model with two different priors on the between-trial
standard deviation, with the frequentist `netmeta` estimates for comparison. The
four analyses agree within 8% for ten regimens and within 15% for upadacitinib.

![Robustness to modelling choices](figures/poster_robustness.png)

**Convergence.** Trace plots of three chains for the between-trial standard
deviation and the odds ratio for upadacitinib 45 mg (random-effects model). The
chains overlap and show no drift. Full diagnostics are in
`results/convergence_diagnostics.csv`.

![Trace plots](figures/fig3_convergence.png)

## Repository layout

```
data/       arm-level counts (39 arms) and the published odds ratios used for comparison
models/     fixed_effects.bug and random_effects.bug (BUGS language)
R/          run_nma.R: data checks, fitting, diagnostics, DIC, comparison, sensitivity
scripts/    make_figures.py and make_poster_figures.py: draw the figures from results/
results/    every table the analysis produces (CSV) and session_info.txt
figures/    network, reproduction (forest) and trace plots
poster/     one-page A3 poster (poster.pdf; rebuild with pdflatex poster.tex from poster/)
docs/       plain-English summary, methods, limitations
```

## How to run (details)

Requirements: R (>= 4.2) with `rjags` and `coda` (JAGS >= 4.3 must be installed
separately); optionally `netmeta` for the frequentist cross-check; Python 3 with
`pandas`, `numpy`, `matplotlib` for the figures.

```bash
Rscript R/run_nma.R          # about one minute; writes results/*.csv
python scripts/make_figures.py
python scripts/make_poster_figures.py   # poster-sized versions
```

Seeds are fixed (`.RNG.seed` per chain), so results should be reproducible on the
same JAGS and R versions; exact digits can differ slightly across versions.
`results/session_info.txt` records the versions used here.

## Methods in brief

- **Outcome:** clinical remission at the end of induction, per the Full Mayo
  score as reported in the source appendix (events / patients randomised).
- **Model:** binomial likelihood with a logit link, in the form of the NICE
  Decision Support Unit Technical Support Document 2 (Dias et al.), with a
  trial-specific baseline and placebo as the reference treatment. Both a
  fixed-effect and a random-effects version are fitted. Multi-arm trials use the
  standard correlation adjustment.
- **Priors:** N(0, variance 10,000) on the treatment effects and on baselines
  (the TSD2 default, assumed here rather than taken from the paper);
  uniform on the between-trial standard deviation, as the paper's methods
  describe (the upper bound of 5 is the TSD2 convention, assumed here).
- **Sampling:** 3 chains, 5,000 adaptation and 20,000 burn-in iterations, then
  40,000 iterations per chain thinned by 4 (30,000 draws in total).
- **Diagnostics:** Gelman–Rubin R-hat, effective sample size, trace plots.
- **Fit:** mean residual deviance against the number of data points, and DIC.
  DIC was computed by hand (the built-in routine failed in this setup) from the
  posterior mean deviance and the deviance at the posterior mean fitted values.
- **Sensitivity:** the between-trial standard deviation prior was replaced by
  a half-normal(0, 1); a frequentist random-effects network meta-analysis
  (`netmeta`) is included as an independent cross-check.

Full details are in `docs/methods.md`.

## Limitations (please read)

1. **A reproduction, not a new finding.** The question, data and model class come
   from the published paper. Nothing here is a clinical recommendation.
2. **Star-shaped network.** Every trial includes placebo, so there are no
   closed loops and the consistency assumption cannot be tested. Indirect
   comparisons between two active drugs rest entirely on it.
3. **Data were not independently verified.** The counts come from a
   author-compiled appendix. They were checked for internal consistency
   (no events above sample size, placebo present in every trial, no duplicate arms)
   but not against the original trial publications.
4. **Industry involvement.** Several authors of the source paper are employed by
   AbbVie, which markets upadacitinib, the treatment with the largest estimated
   effect, and the trials it draws on were industry-sponsored. Check the paper's
   own funding and conflict-of-interest statements.
5. **Published values were read from a figure**, so the comparison is accurate
   only to the printed digits and my reading of them.
6. **Priors:** the treatment-effect prior is an assumption (see above).
   The between-trial heterogeneity is estimated from 18 trials and is poorly
   determined (see credible interval in `results/`); the half-normal sensitivity
   analysis gives a slightly smaller median.
7. **Rankings** (`results/sucra_random_effects.csv`) are included for completeness
   only. With wide, overlapping intervals and no consistency check they should not
   be read as evidence that one drug is better than another.
8. **One outcome in one population** (clinical remission at induction,
   biologic-naive). Response, endoscopic improvement, the biologic-exposed
   population, maintenance and safety outcomes in the source paper are not
   reproduced here.

More detail is in `docs/limitations.md`.

## Data and licence

Code in this repository is released under the MIT licence (`LICENSE`). The trial
counts in `data/` are facts transcribed from the supplementary material of the
paper cited above, which is copyright of its authors and publisher; the
licence status of that supplement was not confirmed when this repository was
assembled. Check the publisher's terms before redistributing the data, and
if in doubt, remove `data/` and re-create it from the supplement using the
instructions in `data/README.md`.

## References

- Panaccione R, et al. *Crohn's & Colitis 360* 2023;5(2):otad009
  (doi:10.1093/crocol/otad009).
- Dias S, Welton NJ, Sutton AJ, Ades AE. NICE DSU Technical Support Document 2:
  a generalised linear modelling framework for pairwise and network meta-analysis
  of randomised controlled trials. 2011.
- Plummer M. JAGS: a program for analysis of Bayesian graphical models using
  Gibbs sampling. *Proceedings of the 3rd International Workshop on Distributed
  Statistical Computing* 2003.
- Salanti G, Ades AE, Ioannidis JPA. Graphical methods and numerical summaries for
  presenting results from multiple-treatment meta-analysis. *J Clin Epidemiol*
  2011;64:163–171.

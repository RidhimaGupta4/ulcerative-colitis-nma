# Methods

## Data

18 randomised trials, 39 arms, 12 treatments (placebo plus 11 active regimens).
Each arm contributes `r` (patients in clinical remission) out of `n` (patients
randomised). Placebo is treatment 1 and is the first arm listed for every trial.
Trials have two arms (15 trials) or three arms (3 trials).

## Model

For trial *i*, arm *k*, with treatment *t[i,k]*:

```
r[i,k] ~ Binomial(p[i,k], n[i,k])
logit(p[i,k]) = mu[i] + delta[i,k]
```

`mu[i]` is the trial-specific log-odds on the trial's first (placebo) arm and
carries a N(0, variance 10,000) prior. `delta[i,1] = 0`.

**Fixed effect:** `delta[i,k] = d[t[i,k]] - d[t[i,1]]`.

**Random effects:** `delta[i,k] ~ Normal(d[t[i,k]] - d[t[i,1]] + sw[i,k], tau_k)`
with a common between-trial standard deviation `sd` (`tau = sd^-2`) and, for
trials with more than two arms, the conditional-distribution adjustment from the
NICE DSU TSD2 (precision multiplied by `2(k-1)/k` and mean shifted by the average
of the earlier arms' deviations).

`d[1] = 0` (placebo) and `d[k] ~ N(0, variance 10,000)` for the other treatments;
`exp(d[k])` is the odds ratio versus placebo. `sd ~ Uniform(0, 5)`.

Model code: `models/fixed_effects.bug`, `models/random_effects.bug`.

## Fitting

JAGS via `rjags`; three chains with distinct fixed seeds; 5,000 adaptation and
20,000 burn-in iterations; 40,000 iterations per chain, thinned by 4, giving 30,000
saved draws. Placebo is the reference; odds ratios are summarised as posterior
median and 2.5th / 97.5th percentiles.

## Convergence and fit

- R-hat (Gelman–Rubin, per parameter, not multivariate) and effective sample size
  for every treatment effect and for `sd`. The constant `d[1]` is excluded.
- Trace plots for `sd` and for one treatment effect (`figures/fig3_convergence.png`).
- Model fit: total residual deviance (posterior mean) compared with the number of
  data points (39); pD and DIC computed by hand as
  `Dbar + pD`, `pD = Dbar - Dhat`, with `Dhat` the deviance evaluated at the
  posterior mean of the fitted event counts.
- No separate hold-out set exists for 18 trials. Model comparison therefore
  uses DIC, which is itself a fit-and-complexity summary and not a test of
  predictive performance; it should not be over-interpreted.

## Sensitivity and cross-checks

- Between-trial sd prior replaced by half-normal(0, 1)
  (`results/sensitivity_halfnormal_sd_prior.csv`, `results/sensitivity_sd_summary.csv`).
- Frequentist random-effects network meta-analysis with `netmeta`
  (`results/frequentist_check_netmeta.csv`). It uses a different estimator and
  gives somewhat lower odds ratios for the highest-ranked drugs (for example 8.9 vs 9.8
  for upadacitinib 45 mg). The difference probably reflects the different estimators
  and the effect of the priors with few trials; it is shown rather than hidden.
- Rank probabilities and SUCRA (`results/sucra_random_effects.csv`), reported as
  secondary output only.

## Comparison with the published analysis

The published random-effects odds ratios for the same population and outcome were
read by eye from the league-table figure in the supplementary appendix
(`data/published_odds_ratios_vs_placebo.csv`). The reproduction is judged by the
ratio of posterior median to published value and by the overlap of the intervals
(`results/comparison_with_published.csv`).

## What was not done

The inconsistency checks that a network with loops would allow (node-splitting,
unrelated mean effects model) were not possible, as every trial includes placebo.
Meta-regression for trial-level covariates, other outcomes, the biologic-exposed
population and maintenance-phase analyses were not attempted.

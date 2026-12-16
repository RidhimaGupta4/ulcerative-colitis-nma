# Limitations and how to read this work

1. **Reproduction, not discovery.** The research question, population, outcome
   and model class come from Panaccione et al. (2023). The contribution here is an
   independent, transparent re-implementation and a check against the published
   numbers.

2. **Star-shaped network.** Every one of the 18 trials has a placebo arm, so the
   evidence graph has no loops. Network meta-analysis relies on the assumption that
   effect modifiers (disease severity, concomitant treatment, placebo response,
   definition of remission) are similar enough across the trials being linked.
   With a star network this cannot be tested statistically; comparisons of two
   active drugs are entirely indirect.

3. **Data provenance.** Counts were transcribed from a author-compiled
   supplementary appendix and checked only for internal consistency. A fuller
   exercise would verify a sample of arms against the original trial reports.

4. **Industry involvement.** Several authors of the source paper are employed by
   AbbVie, which markets upadacitinib (the regimen with the largest estimated
   effect and highest rank), and the included trials were industry-sponsored. The
   paper's own funding and conflict-of-interest statements should be read directly.
   This is noted so that readers can weigh the ranking accordingly; it is not an
   allegation of error.

5. **Published values read from an image.** Differences of a few per cent
   between this reproduction and the published values are within what reading a
   rendered table can introduce, so close agreement should be taken as consistent
   with, not proof of, an identical analysis.

6. **Priors and heterogeneity.** Priors on treatment effects are an assumption
   (TSD2 default). The between-trial standard deviation is weakly identified by
   18 trials: its 95% credible interval spans from near zero to about 0.76 on the
   log-odds scale, and its posterior depends somewhat on the prior (median 0.25
   under uniform(0, 5), 0.20 under half-normal(0, 1)). Treatment-effect intervals
   are wide as a result.

7. **Wide, overlapping intervals.** Credible intervals for many drugs overlap
   heavily and several include or approach an odds ratio of 1. Ranks and SUCRA
   values hide this uncertainty and should not be used to claim that one drug is
   better than another.

8. **Scope.** One outcome (clinical remission at the end of induction) in one
   population (biologic-naive). Dose regimens are treated as separate treatments
   without modelling dose-response. Safety, durability and the biologic-exposed
   population are outside this analysis.

9. **Model comparison.** The fixed-effect and random-effects models have similar
   DIC (70.5 and 71.6) and similar residual deviance relative to the 39 data
   points. DIC differences below about 3 to 5 are conventionally not considered
   meaningful, so the choice between them rests on a priori reasoning
   (clinical heterogeneity between trials), as in the source paper, rather than on
   this comparison.

10. **No clinical advice.** Nothing here should inform treatment decisions.

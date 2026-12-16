# Comparing treatments that have never been compared head to head: a plain-English summary

*This is a reproduction of a published analysis (Panaccione et al., Crohn's &
Colitis 360, 2023), carried out as a statistics exercise. It is not new research
and not medical advice.*

## The question

Ulcerative colitis is a long-term inflammatory bowel disease. In moderate to
severe cases, doctors can choose from several advanced drugs. Each was tested in
its own clinical trial against a placebo (a dummy treatment), but the drugs were
almost never tested directly against each other. So how do you compare them?

## The idea: a network meta-analysis

If drug A beat placebo by a certain amount in one trial, and drug B beat placebo by
a different amount in another trial, you can estimate how A compares with B by
going "through" placebo. Doing this carefully for 11 drugs and 18 trials at once,
while respecting that each trial is a different group of patients, is called a
*network meta-analysis*. The statistical method here is Bayesian: it combines the
trial data with a starting assumption that is deliberately vague, and returns a
range of plausible values rather than a single number.

## What was done

I took the trial counts from the published paper's supplementary appendix: how many
people were in each arm of each trial and how many reached clinical remission
(symptoms essentially gone) by the end of the first phase of treatment, in people
who had not previously taken a biologic drug. I wrote two statistical models in
the BUGS language and fitted them with the JAGS program. One model assumes that
every trial is estimating exactly the same effect; the other allows the true effect
to vary a little from trial to trial. Then I compared my results with the numbers
the authors published.

## What was found

For each drug the result is an *odds ratio* versus placebo: a number above 1 means
more people reached remission than on placebo, and the bigger the number, the
bigger the difference. For the 11 drug regimens, my estimates matched the
published ones to within about 3% (for example, upadacitinib 45 mg: 9.8 here, 9.6
published; infliximab 5 mg/kg: 3.9 and 3.9). The *credible interval* is the range
that, given the model and data, contains the true value with 95% probability. These
intervals are wide: for several drugs (filgotinib at both doses, ustekinumab and
adalimumab) the interval stretches down to about 1 or just below it, meaning the
data are still compatible with little or no benefit. That is what you would expect
from a modest number of trials.

Two checks suggest the computer fitting itself was reliable: three independent runs
agreed with each other, and the model reproduced the observed counts about as
well as one would hope. The fixed-effect and random-effects models fit about
equally well, so the data do not strongly favour one over the other. The estimate
of how much true effects vary between trials is small but very uncertain (18
trials is not much).

## What this does not show

- **It does not tell anyone which drug to take.** Individual patients differ, and
  this looks only at one outcome at one time point, not side effects or how long
  benefits last.
- **It cannot check its own main assumption.** Comparing two drugs "through"
  placebo assumes the patient groups in different trials are similar enough. If
  there were trials comparing drugs directly, we could test that. Here there are
  none, so the assumption is untested.
- **The data were not independently verified.** I used the numbers in the paper's
  appendix, which was prepared by the study team, without re-checking them against
  every original trial report.
- **There is industry involvement in the original study.** Several of its authors
  work for the company that makes upadacitinib, the drug that came out on top, and
  the trials it draws on were industry-sponsored. That does not make the result
  wrong, but it is a reason to read the ranking cautiously.
- **My comparison with the published numbers is approximate.** The published
  estimates were only available as a picture, so I read the values from it.

## Why do this at all?

Reproducing a published analysis is a good test of understanding: if you can
rebuild the model from the description and get the same answers, you probably
understand it. Everything needed to repeat the work, including the code, the data
and the settings, is in this repository.

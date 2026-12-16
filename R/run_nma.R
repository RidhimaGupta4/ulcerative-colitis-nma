# Bayesian network meta-analysis of induction clinical remission in
# biologic-naive ulcerative colitis: reproduction of a published analysis.
# Fixed- and random-effects binomial-logit models (NICE DSU TSD2 form),
# fitted in JAGS with the BUGS model language.
#
# Run from the repository root:  Rscript R/run_nma.R
# Needs: rjags (and JAGS >= 4.3), coda. Optional: netmeta (frequentist check).

suppressPackageStartupMessages({ library(rjags); library(coda) })

set.seed(20260101)
N_CHAINS <- 3; N_ADAPT <- 5000; N_BURN <- 20000; N_KEEP <- 40000; THIN <- 4
dir.create("results", showWarnings = FALSE)

## ---- 1. data -------------------------------------------------------------
dat <- read.csv("data/arm_level_bio_naive_induction_remission.csv",
                stringsAsFactors = FALSE)
stopifnot(!anyNA(dat), all(dat$n_remission >= 0),
          all(dat$n_remission <= dat$n_randomised))
trts <- c("PBO", sort(setdiff(unique(dat$arm), "PBO")))   # placebo = treatment 1
dat$t <- match(dat$arm, trts)
studies <- unique(dat$study)
ns <- length(studies); nt <- length(trts)
na <- as.integer(table(factor(dat$study, levels = studies)))
maxa <- max(na)
tm <- rm <- nm <- matrix(NA, ns, maxa)
for (i in seq_len(ns)) {
  s <- dat[dat$study == studies[i], ]
  s <- s[order(s$t), ]                       # placebo (t = 1) first in every trial
  stopifnot(s$t[1] == 1, !anyDuplicated(s$t))
  tm[i, seq_len(nrow(s))] <- s$t
  rm[i, seq_len(nrow(s))] <- s$n_remission
  nm[i, seq_len(nrow(s))] <- s$n_randomised
}
jdata <- list(ns = ns, nt = nt, na = na, t = tm, r = rm, n = nm)
cat(sprintf("%d trials, %d arms, %d treatments\n", ns, nrow(dat), nt))

## ---- 2. fit --------------------------------------------------------------
fit_model <- function(file, extra = character(), seed_base = 1, model_text = NULL) {
  if (!is.null(model_text)) { tf <- tempfile(fileext = ".bug"); writeLines(model_text, tf); file <- tf }
  inits <- lapply(seq_len(N_CHAINS), function(k)
    list(.RNG.name = "base::Mersenne-Twister", .RNG.seed = seed_base * 100 + k))
  m <- jags.model(file, data = jdata, inits = inits, n.chains = N_CHAINS,
                  n.adapt = N_ADAPT, quiet = TRUE)
  update(m, N_BURN, progress.bar = "none")
  vars <- c("d", "totresdev", "rhat", extra)
  coda.samples(m, vars, n.iter = N_KEEP, thin = THIN, progress.bar = "none")
}
cols <- function(s, pat) which(grepl(pat, varnames(s)))

fits <- list(
  FE = fit_model("models/fixed_effects.bug", seed_base = 1),
  RE = fit_model("models/random_effects.bug", extra = "sd", seed_base = 2)
)

## ---- 3. convergence ------------------------------------------------------
diag_rows <- list()
for (nm_ in names(fits)) {
  s <- fits[[nm_]]
  keep <- varnames(s)[grepl("^d\\[", varnames(s)) & varnames(s) != "d[1]" |
                      varnames(s) == "sd"]
  ss <- s[, keep]
  gd <- gelman.diag(ss, multivariate = FALSE)$psrf[, 1]
  es <- effectiveSize(ss)
  diag_rows[[nm_]] <- data.frame(model = nm_, parameter = keep, rhat = gd, ess = es)
}
diagnostics <- do.call(rbind, diag_rows)
write.csv(diagnostics, "results/convergence_diagnostics.csv", row.names = FALSE)

## ---- 4. model fit: residual deviance and DIC (computed by hand) ----------
dic_for <- function(s) {
  m <- as.matrix(s)
  dbar <- mean(m[, "totresdev"])
  rh <- colMeans(m[, grepl("^rhat\\[", colnames(m))])
  idx <- do.call(rbind, lapply(colnames(m)[grepl("^rhat\\[", colnames(m))], function(z)
    as.integer(strsplit(gsub("rhat\\[|\\]", "", z), ",")[[1]])))
  rr <- jdata$r[idx]; nn <- jdata$n[idx]
  xlogy <- function(a, b) ifelse(a == 0, 0, a * log(a / b))
  dhat <- sum(2 * (xlogy(rr, rh) + xlogy(nn - rr, nn - rh)))
  c(Dbar = dbar, Dhat = dhat, pD = dbar - dhat, DIC = dbar + (dbar - dhat))
}
fit_stats <- do.call(rbind, lapply(fits, dic_for))
fit_stats <- data.frame(model = rownames(fit_stats), n_data_points = nrow(dat), fit_stats)
write.csv(fit_stats, "results/model_fit.csv", row.names = FALSE)

## ---- 5. treatment effects ------------------------------------------------
summ_or <- function(s, label) {
  m <- as.matrix(s)
  d <- m[, paste0("d[", 2:nt, "]")]
  colnames(d) <- trts[-1]
  q <- t(apply(exp(d), 2, quantile, c(.5, .025, .975)))
  data.frame(model = label, treatment = rownames(q), OR_median = q[, 1],
             CrI_lower = q[, 2], CrI_upper = q[, 3], row.names = NULL)
}
or_all <- rbind(summ_or(fits$FE, "FE"), summ_or(fits$RE, "RE"))
write.csv(or_all, "results/odds_ratios_vs_placebo.csv", row.names = FALSE)

sdm <- as.matrix(fits$RE)[, "sd"]
write.csv(data.frame(median = median(sdm), CrI_lower = quantile(sdm, .025),
                     CrI_upper = quantile(sdm, .975), row.names = NULL),
          "results/between_trial_sd_random_effects.csv", row.names = FALSE)

## ---- 6. comparison with the published odds ratios -------------------------
pub <- read.csv("data/published_odds_ratios_vs_placebo.csv")
re <- or_all[or_all$model == "RE", ]
cmp <- merge(re, pub, by = "treatment")
cmp$ratio_RE_to_published <- cmp$OR_median / cmp$published_OR
cmp <- cmp[order(-cmp$published_OR), ]
write.csv(cmp, "results/comparison_with_published.csv", row.names = FALSE)

## ---- 7. rank probabilities (secondary; see docs/limitations.md) -----------
dm <- as.matrix(fits$RE)[, paste0("d[", 1:nt, "]")]       # higher d = more remission
ranks <- t(apply(dm, 1, function(x) rank(-x)))
colnames(ranks) <- trts
rank_prob <- sapply(trts, function(z) tabulate(ranks[, z], nt) / nrow(ranks))
rownames(rank_prob) <- paste0("rank", 1:nt)
sucra <- apply(rank_prob, 2, function(p) sum(cumsum(p)[-nt]) / (nt - 1))
write.csv(data.frame(treatment = names(sucra), SUCRA = as.numeric(sucra),
                     row.names = NULL)[order(-sucra), ],
          "results/sucra_random_effects.csv", row.names = FALSE)

## ---- 8. sensitivity: prior for the between-trial sd ------------------------
re_text <- readLines("models/random_effects.bug")
re_hn <- sub("sd ~ dunif\\(0,5\\)", "sd ~ dnorm(0, 1) T(0,)", re_text)   # half-normal(0, 1)
stopifnot(!identical(re_hn, re_text))
fit_hn <- fit_model(NULL, extra = "sd", seed_base = 3, model_text = re_hn)
or_hn <- summ_or(fit_hn, "RE_halfnormal_sd")
sd_hn <- as.matrix(fit_hn)[, "sd"]
write.csv(or_hn, "results/sensitivity_halfnormal_sd_prior.csv", row.names = FALSE)
write.csv(data.frame(prior = c("uniform(0,5)", "half-normal(0,1)"),
                     sd_median = c(median(sdm), median(sd_hn)),
                     CrI_lower = c(quantile(sdm, .025), quantile(sd_hn, .025)),
                     CrI_upper = c(quantile(sdm, .975), quantile(sd_hn, .975))),
          "results/sensitivity_sd_summary.csv", row.names = FALSE)

## ---- 9. frequentist cross-check (optional) -------------------------------
if (requireNamespace("netmeta", quietly = TRUE)) {
  suppressPackageStartupMessages(library(netmeta))
  pw <- pairwise(treat = arm, event = n_remission, n = n_randomised,
                 studlab = study, data = dat, sm = "OR")
  nmf <- netmeta(pw, reference.group = "PBO", common = FALSE, random = TRUE)
  est <- nmf$TE.random[, "PBO"]
  lo  <- nmf$lower.random[, "PBO"]; hi <- nmf$upper.random[, "PBO"]
  fq <- data.frame(treatment = names(est), OR = exp(est), CI_lower = exp(lo),
                   CI_upper = exp(hi), row.names = NULL)
  fq <- fq[fq$treatment != "PBO", ]
  write.csv(fq, "results/frequentist_check_netmeta.csv", row.names = FALSE)
  write.csv(data.frame(tau = nmf$tau, I2 = nmf$I2, Q = nmf$Q, df = nmf$df.Q),
            "results/frequentist_heterogeneity.csv", row.names = FALSE)
}

## ---- 10. thinned draws for trace plots; session info ----------------------
tr <- do.call(rbind, lapply(seq_len(N_CHAINS), function(k) {
  m <- as.matrix(fits$RE[[k]])
  idx <- seq(1, nrow(m), by = 10)
  data.frame(chain = k, iter = idx, sd = m[idx, "sd"],
             UPA45 = exp(m[idx, paste0("d[", match("UPA45", trts), "]")]),
             INF5 = exp(m[idx, paste0("d[", match("INF5", trts), "]")]))
}))
write.csv(tr, "results/trace_random_effects.csv", row.names = FALSE)
si <- capture.output(sessionInfo())
si <- si[!grepl("BLAS|LAPACK", si)]          # machine-specific library paths
writeLines(c(si,
             paste("JAGS:", paste(rjags::jags.version(), collapse = "."))),
           "results/session_info.txt")
cat("done\n")

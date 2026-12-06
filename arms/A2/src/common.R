# Shared helpers: reading a dataset and the chosen estimator.
suppressMessages(library(bartCause))

read_ds <- function(path) {
  d <- read.csv(gzfile(path), stringsAsFactors = TRUE)
  stopifnot(nrow(d) == 4802, all(c("z", "y") %in% names(d)), !anyNA(d))
  d
}

covars <- function(d) d[, grep("^x_", names(d))]

# BART outcome model with a BART propensity score as an extra covariate (bartCause defaults: ps-BART).
# Returns ITEs for every row and the SATT with a 95% posterior interval.
#   ite_kind = "literal": posterior mean of y_i(1) - y_i(0), using the observed outcome for the factual arm
#              (treated: y_i - mu0_i; control: mu1_i - y_i). This is the TASK.md definition.
#   SATT draws use the observed y for treated and posterior-predictive draws of y_i(0) (mu0 draw + noise draw).
fit_bart <- function(y, z, X, use_ps = TRUE, seed = 20595, n.samples = 500, n.burn = 500, n.chains = 4,
                     n.threads = 4) {
  fit <- bartc(y, z, X, method.rsp = "bart", method.trt = if (use_ps) "bart" else "none",
               estimand = "ate", n.samples = n.samples, n.burn = n.burn, n.chains = n.chains,
               n.threads = n.threads, seed = seed, verbose = FALSE)
  m1 <- extract(fit, "mu.1"); m0 <- extract(fit, "mu.0"); sig <- extract(fit, "sigma")
  tr <- which(z == 1)
  set.seed(seed)
  eps <- matrix(rnorm(nrow(m0) * length(tr)), nrow(m0)) * sig
  satt_draws <- mean(y[tr]) - rowMeans(m0[, tr, drop = FALSE] + eps)
  mu1 <- colMeans(m1); mu0 <- colMeans(m0)
  ite_mu <- mu1 - mu0
  ite_lit <- ifelse(z == 1, y - mu0, mu1 - y)
  list(satt = mean(satt_draws), lo = unname(quantile(satt_draws, 0.025)),
       hi = unname(quantile(satt_draws, 0.975)), satt_mu = mean(ite_mu[tr]),
       ite_mu = ite_mu, ite_lit = ite_lit, sigma = mean(sig), ps = fitted(fit, "p.score"), mu0 = mu0)
}

# Doubly robust (AIPW) correction of the ATT, using the BART posterior-mean mu0 and the BART propensity score.
#   est = mean_treated(y - mu0) - sum_controls[ w (y - mu0) ] / n_treated,  w = e / (1 - e), e capped at ps_cap.
# 95% interval from the influence function (normal approximation).
dr_att <- function(y, z, mu0, ps, ps_cap = 0.95) {
  e <- pmin(ps, ps_cap); n <- length(y); p1 <- mean(z)
  r <- y - mu0
  est <- mean(r[z == 1]) - sum((e / (1 - e) * r)[z == 0]) / sum(z)
  phi <- (z * (r - est) - (1 - z) * e / (1 - e) * r) / p1
  se <- sd(phi) / sqrt(n)
  list(est = est, se = se, lo = est - 1.96 * se, hi = est + 1.96 * se)
}

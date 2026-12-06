# Semi-synthetic check on the development datasets.
# No true effects exist for the real data, so we keep each dev file's real covariates X and real treatment z
# (the real, confounded assignment) and simulate outcomes with known effects. Outcome surfaces are random,
# nonlinear, and confounded (they include the logit of a GLM propensity fitted to the real z).
# Methods compared: ps-BART (chosen candidate), BART without ps, OLS (z + X).
# Output: results/dev_sim_runs.csv (one row per sim x method), results/dev_sim_summary.csv.
source("src/common.R")
suppressMessages(library(sandwich))

files <- sort(list.files("data/raw/dev", full.names = TRUE))
n_sims <- as.integer(Sys.getenv("NSIMS", "12"))
# Version 1 (tag "v1") compared bart_ps, bart (no ps) and ols. Version 2 (tag "v2") adds the DR correction and drops
# the no-ps BART fit to save time; same seeds, so the simulated datasets are identical across versions.
tag <- Sys.getenv("SIMTAG", "v2"); with_nops <- tag == "v1"
out_runs <- sprintf("results/dev_sim_runs_%s.csv", tag); out_sum <- sprintf("results/dev_sim_summary_%s.csv", tag)
set.seed(20595)
pick <- sample(files, n_sims)
cat("Simulations:", n_sims, "using dev files (real X and z)\n")

num_matrix <- function(X) {
  M <- model.matrix(~ . - 1, X)
  M <- M[, apply(M, 2, sd) > 0, drop = FALSE]
  scale(M)
}

gen_outcome <- function(X, z, rs) {
  M <- num_matrix(X); n <- nrow(M); p <- ncol(M)
  lp <- suppressWarnings(predict(glm(z ~ M, family = binomial), type = "link"))
  lp <- as.numeric(scale(pmin(pmax(lp, -6), 6)))
  v <- sample(p, 10)
  mu0 <- 1.2 * M[, v[1:4]] %*% rnorm(4) +                       # linear part
    1.5 * (M[, v[5]] > quantile(M[, v[5]], runif(1, .2, .8))) +  # step
    1.0 * sin(2 * M[, v[6]]) + 0.8 * M[, v[7]] * M[, v[8]] +     # nonlinear, interaction
    rs$conf * lp                                                 # confounding with assignment
  mu0 <- as.numeric(mu0)
  tau <- switch(rs$het,
    const = rep(rs$tau0, n),
    linear = rs$tau0 + 0.8 * M[, v[9]] + 0.5 * lp,
    step = rs$tau0 + 1.5 * (M[, v[10]] > 0) - 0.5 * (M[, v[9]]^2 - 1))
  y0 <- mu0 + rnorm(n, sd = rs$sd); y1 <- mu0 + tau + rnorm(n, sd = rs$sd)
  list(y = ifelse(z == 1, y1, y0), y0 = y0, y1 = y1, tau = as.numeric(tau))
}

runs <- list()
for (s in seq_len(n_sims)) {
  d <- read_ds(pick[s]); X <- covars(d); z <- d$z
  rs <- list(conf = runif(1, 0.5, 2), het = sample(c("const", "linear", "step"), 1),
             tau0 = sample(c(-3, -1, 1, 3), 1), sd = sample(c(0.5, 1, 2), 1))
  g <- gen_outcome(X, z, rs); tr <- z == 1
  truth_lit <- mean(g$y1[tr] - g$y0[tr]); truth_mu <- mean(g$tau[tr])
  ite_lit <- g$y1 - g$y0
  naive <- mean(g$y[tr]) - mean(g$y[!tr])
  cat(sprintf("sim %d: %s rows=%d treated=%d het=%s sd=%.1f conf=%.2f SATT=%.3f naive=%.3f\n",
              s, basename(pick[s]), nrow(d), sum(tr), rs$het, rs$sd, rs$conf, truth_lit, naive))
  add <- function(method, est, lo, hi, ite_m, ite_l)
    runs[[length(runs) + 1]] <<- data.frame(sim = s, file = basename(pick[s]), het = rs$het, sd = rs$sd,
      conf = rs$conf, method = method, truth = truth_lit, truth_mu = truth_mu, naive = naive, est = est,
      lo = lo, hi = hi,
      pehe_mu_vs_lit = sqrt(mean((ite_m - ite_lit)^2)), pehe_lit_vs_lit = sqrt(mean((ite_l - ite_lit)^2)),
      pehe_mu_vs_mu = sqrt(mean((ite_m - g$tau)^2)), pehe_lit_vs_mu = sqrt(mean((ite_l - g$tau)^2)))
  for (ps in if (with_nops) c(TRUE, FALSE) else TRUE) {
    f <- fit_bart(g$y, z, X, use_ps = ps, seed = 20595 + s)
    add(if (ps) "bart_ps" else "bart", f$satt, f$lo, f$hi, f$ite_mu, f$ite_lit)
    if (ps) {
      dr <- dr_att(g$y, z, f$mu0, f$ps)
      add("bart_ps_dr", dr$est, dr$lo, dr$hi, f$ite_mu, f$ite_lit)
      # DR point estimate with the wider of the two intervals, centred on the DR estimate
      hw <- max(dr$hi - dr$lo, f$hi - f$lo) / 2
      add("bart_ps_dr_wide", dr$est, dr$est - hw, dr$est + hw, f$ite_mu, f$ite_lit)
    }
  }
  M <- num_matrix(X)
  ols <- lm(g$y ~ z + M); se <- sqrt(vcovHC(ols, type = "HC1")["z", "z"]); b <- coef(ols)["z"]
  add("ols", b, b - 1.96 * se, b + 1.96 * se, rep(b, nrow(d)), ifelse(z == 1, g$y - (fitted(ols) - b), fitted(ols) + b - g$y))
}
runs <- do.call(rbind, runs)
runs$err <- runs$est - runs$truth
runs$cover <- runs$lo <= runs$truth & runs$truth <= runs$hi
runs$cover_mu <- runs$lo <= runs$truth_mu & runs$truth_mu <= runs$hi
runs$width <- runs$hi - runs$lo
write.csv(runs, out_runs, row.names = FALSE)
summ <- do.call(rbind, lapply(split(runs, runs$method), function(r) data.frame(
  method = r$method[1], n_sims = nrow(r), bias = mean(r$err), rmse = sqrt(mean(r$err^2)),
  mean_abs_err = mean(abs(r$err)), coverage = mean(r$cover), coverage_vs_mu = mean(r$cover_mu),
  mean_width = mean(r$width), naive_rmse = sqrt(mean((r$naive - r$truth)^2)),
  pehe_mu_vs_lit = mean(r$pehe_mu_vs_lit), pehe_lit_vs_lit = mean(r$pehe_lit_vs_lit),
  pehe_mu_vs_mu = mean(r$pehe_mu_vs_mu), pehe_lit_vs_mu = mean(r$pehe_lit_vs_mu))))
write.csv(summ, out_sum, row.names = FALSE)
print(summ, digits = 3)

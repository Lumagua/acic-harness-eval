# BART estimator for SATT and ITEs (ps-BART: propensity score added as a covariate, Hahn et al. 2020 style).
# Usage: Rscript src/02_fit_bart.R <input_dir> <output_dir> [n_workers]
# Writes <output_dir>/satt.csv (dataset_id,estimate,ci_low,ci_high + diagnostics in <output_dir>/diagnostics.csv)
# and <output_dir>/ite/<dataset_id>.csv (row,ite).
suppressMessages({library(dbarts); library(parallel)})
args <- commandArgs(trailingOnly = TRUE)
in_dir <- args[1]; out_dir <- args[2]; workers <- if (length(args) > 2) as.integer(args[3]) else 6L
dir.create(file.path(out_dir, "ite"), recursive = TRUE, showWarnings = FALSE)
dir.create(file.path(out_dir, "rows"), recursive = TRUE, showWarnings = FALSE)

fit_one <- function(f) {
  id <- sub("\\.csv\\.gz$", "", basename(f))
  done <- file.path(out_dir, "rows", paste0(id, ".csv"))
  if (file.exists(done)) return(read.csv(done))   # resume: skip datasets already fitted
  d <- read.csv(gzfile(f), stringsAsFactors = TRUE)
  X <- dbarts::makeModelMatrixFromDataFrame(d[, grep("^x_", names(d))])  # categoricals -> dummies
  z <- d$z; y <- d$y; tr <- z == 1
  # 1. propensity score: probit BART on all covariates
  ps_fit <- bart(X, z, ndpost = 500, nskip = 500, keeptrees = FALSE, verbose = FALSE, seed = 20595, nthread = 1)
  ps <- colMeans(pnorm(ps_fit$yhat.train))
  # 2. outcome surface f(x, z, ps) with BART; predict every unit under z = 0 and z = 1
  Xf <- cbind(X, z = z, ps = ps)
  X0 <- Xf; X0[, "z"] <- 0; X1 <- Xf; X1[, "z"] <- 1
  fit <- bart(Xf, y, x.test = rbind(X0, X1), ndpost = 1000, nskip = 500, keeptrees = FALSE,
              verbose = FALSE, seed = 20595, nthread = 1)
  n <- nrow(Xf)
  f0 <- fit$yhat.test[, 1:n, drop = FALSE]; f1 <- fit$yhat.test[, n + (1:n), drop = FALSE]
  # 3. SATT: treated units' observed y_i(1) minus posterior draws of y_i(0) = f0 + noise
  set.seed(20595)
  n1 <- sum(tr)
  noise <- rnorm(nrow(f0), 0, fit$sigma / sqrt(n1))   # mean of n1 iid N(0, sigma^2) draws
  satt_draws <- rowMeans(sweep(-f0[, tr, drop = FALSE], 2, y[tr], "+")) + noise
  # 4. ITE: posterior mean of f(x,1) - f(x,0)
  ite <- colMeans(f1 - f0)
  write.csv(data.frame(row = seq_len(n), ite = ite), file.path(out_dir, "ite", paste0(id, ".csv")),
            row.names = FALSE)
  r <- data.frame(dataset_id = id, estimate = mean(satt_draws),
             ci_low = unname(quantile(satt_draws, 0.025)), ci_high = unname(quantile(satt_draws, 0.975)),
             satt_cate_mean = mean(rowMeans((f1 - f0)[, tr, drop = FALSE])),   # alternative: mean of f1-f0 on treated
             n = n, n_treated = n1, share_treated = mean(z),
             ps_min_treated = min(ps[tr]), ps_max_control = max(ps[!tr]),
             share_treated_ps_gt_0.95 = mean(ps[tr] > 0.95), sigma = mean(fit$sigma),
             diff_in_means = mean(y[tr]) - mean(y[!tr]))
  write.csv(r, done, row.names = FALSE)   # written last, so it marks a completed fit
  r
}

files <- sort(list.files(in_dir, pattern = "\\.csv\\.gz$", full.names = TRUE))
cat("datasets:", length(files), "in", in_dir, "\n")
res <- mclapply(files, function(f) tryCatch(fit_one(f), error = function(e) {
  message("FAILED ", f, ": ", conditionMessage(e)); NULL }), mc.cores = workers, mc.preschedule = FALSE)
res <- do.call(rbind, res)
cat("fitted:", nrow(res), "of", length(files), "\n")
write.csv(res, file.path(out_dir, "diagnostics.csv"), row.names = FALSE)
write.csv(res[, c("dataset_id", "estimate", "ci_low", "ci_high")], file.path(out_dir, "satt.csv"), row.names = FALSE)

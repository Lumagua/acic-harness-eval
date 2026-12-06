# Fit BART (bartCause) to each dataset and write the SATT, its 95% interval and per-unit effects.
# Usage: Rscript src/03_fit_bart.R <input_dir> <output_dir> <method> [shard] [n_shards]
#   method: "bart_ps" = response BART with a BART propensity score added as a covariate (method.trt = "bart")
#           "bart"    = response BART only (method.trt = "none")
# Output: <output_dir>/satt_<shard>.csv (dataset_id, estimate, ci_low, ci_high, sd, seconds)
#         (also dr, se_if: AIPW-ATT estimate and influence-function se built from the same fit, see below)
#         <output_dir>/ite/<dataset_id>.csv (row, ite) with ite = posterior mean of mu1(x_i) - mu0(x_i)
# The model is fitted with estimand "ate" so that mu0 and mu1 draws exist for every unit (with "att", bartCause only
# returns them for treated units). SATT draw s = mean over treated i of [ y_i - mu0_s(x_i) - e_is ], e_is ~ N(0, sigma_s):
# observed y for y(1), posterior predictive draw of y(0). Estimate = mean of the draws; 95% interval = 2.5% and 97.5%
# quantiles. Checked in scratch/bart_extract.R to match bartCause's own summary(estimand "att", target "sate").
suppressMessages(library(bartCause))
args <- commandArgs(trailingOnly = TRUE)
in_dir <- args[1]; out_dir <- args[2]; method <- args[3]
shard <- if (length(args) >= 4) as.integer(args[4]) else 0L
n_shards <- if (length(args) >= 5) as.integer(args[5]) else 1L
dir.create(file.path(out_dir, "ite"), recursive = TRUE, showWarnings = FALSE)
files <- sort(list.files(in_dir, pattern = "\\.csv\\.gz$", full.names = TRUE))
files <- files[(seq_along(files) - 1) %% n_shards == shard]
out_file <- file.path(out_dir, sprintf("satt_%d.csv", shard))
done <- if (file.exists(out_file)) read.csv(out_file)$dataset_id else character(0)
trt <- switch(method, bart_ps = "bart", bart = "none")
for (f in files) {
  id <- sub("\\.csv\\.gz$", "", basename(f))
  if (id %in% done) next
  d <- read.csv(gzfile(f))
  for (v in c("x_2", "x_21", "x_24")) d[[v]] <- factor(d[[v]])
  X <- d[, grep("^x_", names(d))]
  t0 <- Sys.time()
  fit <- bartc(d$y, d$z, X, estimand = "ate", method.rsp = "bart", method.trt = trt,
               n.chains = 4, n.threads = 4, seed = 20595, verbose = FALSE)
  mu0 <- extract(fit, "mu.0", combineChains = TRUE); mu1 <- extract(fit, "mu.1", combineChains = TRUE)
  sig <- extract(fit, "sigma", combineChains = TRUE)
  tr <- d$z == 1
  set.seed(20595)
  draws <- vapply(seq_len(nrow(mu0)), function(k) mean(d$y[tr] - mu0[k, tr] - rnorm(sum(tr), 0, sig[k])), 0)
  s <- data.frame(estimate = mean(draws), sd = sd(draws), ci.lower = unname(quantile(draws, 0.025)),
                  ci.upper = unname(quantile(draws, 0.975)))
  ite <- colMeans(mu1 - mu0)
  # Doubly robust check from the same fit: m0 = posterior mean of mu0, ps = bartCause's BART propensity (clipped to
  # [0.01, 0.99]). dr = (1/n1) sum_i [z_i r_i - (1 - z_i) ps_i/(1 - ps_i) r_i], r_i = y_i - m0_i;
  # se_if = sd(phi)/sqrt(n), phi_i = [z_i (r_i - dr) - (1 - z_i) ps_i/(1 - ps_i) r_i] / mean(z).
  m0 <- colMeans(mu0)
  ps <- if (trt == "none") rep(mean(tr), nrow(d)) else pmin(pmax(fitted(fit, type = "p.score"), 0.01), 0.99)
  stopifnot(length(ps) == nrow(d))
  r <- d$y - m0; w <- ps / (1 - ps)
  dr <- sum(tr * r - (1 - tr) * w * r) / sum(tr)
  phi <- (tr * (r - dr) - (1 - tr) * w * r) / mean(tr)
  se_if <- sd(phi) / sqrt(nrow(d))
  stopifnot(length(ite) == nrow(d), all(is.finite(ite)))
  write.csv(data.frame(row = seq_len(nrow(d)), ite = ite), file.path(out_dir, "ite", paste0(id, ".csv")),
            row.names = FALSE)
  row <- data.frame(dataset_id = id, estimate = s$estimate, ci_low = s$ci.lower, ci_high = s$ci.upper,
                    sd = s$sd, dr = dr, se_if = se_if, seconds = as.numeric(difftime(Sys.time(), t0, units = "secs")))
  write.table(row, out_file, sep = ",", row.names = FALSE, col.names = !file.exists(out_file), append = TRUE)
  cat(sprintf("%s: n=%d treated=%d satt=%.3f [%.3f, %.3f] dr=%.3f se_if=%.3f (%.0fs)\n", id, nrow(d), sum(d$z),
              s$estimate, s$ci.lower, s$ci.upper, dr, se_if, row$seconds))
}

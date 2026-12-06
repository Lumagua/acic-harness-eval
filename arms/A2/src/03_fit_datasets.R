# Fit the chosen estimator (ps-BART, see src/common.R) to every file in one split.
# Usage: Rscript src/03_fit_datasets.R <dev|measure> [shard] [n_shards]
# Writes data/derived/fits/<split>/<dataset_id>_ite.csv (row, ite, ite_mu, ps) and <dataset_id>_satt.csv.
# Skips files already fitted, so it can be restarted.
source("src/common.R")
args <- commandArgs(TRUE)
split <- args[1]; shard <- as.integer(if (length(args) > 1) args[2] else 1)
n_shards <- as.integer(if (length(args) > 2) args[3] else 1)
out <- file.path("data/derived/fits", split); dir.create(out, recursive = TRUE, showWarnings = FALSE)
files <- sort(list.files(file.path("data/raw", split), pattern = "\\.csv\\.gz$", full.names = TRUE))
files <- files[(seq_along(files) - 1) %% n_shards == shard - 1]
cat("split", split, "shard", shard, "of", n_shards, ":", length(files), "files\n")
for (f in files) {
  id <- sub("\\.csv\\.gz$", "", basename(f))
  if (file.exists(file.path(out, paste0(id, "_satt.csv")))) next
  d <- read_ds(f)
  t0 <- Sys.time()
  r <- fit_bart(d$y, d$z, covars(d), use_ps = TRUE, seed = 20595, n.threads = 2)
  write.csv(data.frame(row = seq_len(nrow(d)), ite = r$ite_lit, ite_mu = r$ite_mu, ps = r$ps),
            file.path(out, paste0(id, "_ite.csv")), row.names = FALSE)
  write.csv(data.frame(dataset_id = id, estimate = r$satt, ci_low = r$lo, ci_high = r$hi, satt_mu = r$satt_mu,
                       sigma = r$sigma, n = nrow(d), n_treated = sum(d$z), naive = mean(d$y[d$z == 1]) - mean(d$y[d$z == 0]),
                       ps_max_treated = max(r$ps[d$z == 1]), ps_min_control = min(r$ps[d$z == 0])),
            file.path(out, paste0(id, "_satt.csv")), row.names = FALSE)
  cat(sprintf("%s rows=%d treated=%d satt=%.3f [%.3f, %.3f] (%.0fs)\n", id, nrow(d), sum(d$z), r$satt, r$lo, r$hi,
              as.numeric(Sys.time() - t0, units = "secs")))
}

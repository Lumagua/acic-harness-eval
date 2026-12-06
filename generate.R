# Generate the ACIC 2016 datasets for the harness test.
# Spec: decisions 1, 2, 4 and 10; task T2.
#
# Writes, for every setting (1-77) and every development and measurement seed in seeds.json:
#   agent_data/<split>/<dataset_id>.csv.gz  covariates x_1..x_58, z, y   (what an arm may read)
#   truth/units/<dataset_id>.csv.gz         z, y.0, y.1, mu.0, mu.1, e    (never copied to an arm)
#   truth/datasets.csv                      dataset_id, split, setting, seed, n, n_treated, satt, catt
# Reserved seeds are NOT generated here: they stay unseen for the future regression test.
#
# satt = mean over treated units of (y.1 - y.0)  -- the paper's estimand (Dorie et al. 2019, sec. 3.1 and 6)
# catt = mean over treated units of (mu.1 - mu.0) -- the paper's "oracle", kept for a sensitivity analysis
#
# Run from this folder:  Rscript generate.R

suppressPackageStartupMessages({
  library(aciccomp2016)
  library(jsonlite)
})

plan <- fromJSON("seeds.json")
set.seed(20261116)  # only for the opaque dataset ids

dir.create("agent_data/dev", recursive = TRUE, showWarnings = FALSE)
dir.create("agent_data/measure", recursive = TRUE, showWarnings = FALSE)
dir.create("truth/units", recursive = TRUE, showWarnings = FALSE)

x <- input_2016
names(x) <- paste0("x_", seq_len(ncol(x)))

jobs <- do.call(rbind, lapply(names(plan$settings), function(s) {
  p <- plan$settings[[s]]
  rbind(data.frame(setting = as.integer(s), seed = p$dev, split = "dev"),
        data.frame(setting = as.integer(s), seed = p$measure, split = "measure"))
}))
jobs$dataset_id <- replicate(nrow(jobs), paste(sample(c(0:9, letters[1:6]), 10, TRUE), collapse = ""))
stopifnot(!anyDuplicated(jobs$dataset_id))
jobs <- jobs[sample(nrow(jobs)), ]  # file order does not reveal the setting

write_gz <- function(df, path) {
  con <- gzfile(path, "w")
  write.csv(df, con, row.names = FALSE)
  close(con)
}

rows <- vector("list", nrow(jobs))
for (i in seq_len(nrow(jobs))) {
  j <- jobs[i, ]
  d <- dgp_2016(input_2016, j$setting, j$seed)
  write_gz(cbind(x, z = d$z, y = d$y), file.path("agent_data", j$split, paste0(j$dataset_id, ".csv.gz")))
  write_gz(data.frame(z = d$z, y.0 = d$y.0, y.1 = d$y.1, mu.0 = d$mu.0, mu.1 = d$mu.1, e = d$e),
           file.path("truth/units", paste0(j$dataset_id, ".csv.gz")))
  t <- d$z == 1
  rows[[i]] <- data.frame(dataset_id = j$dataset_id, split = j$split, setting = j$setting, seed = j$seed,
                          n = length(d$z), n_treated = sum(t),
                          satt = mean(d$y.1[t] - d$y.0[t]), catt = mean(d$mu.1[t] - d$mu.0[t]))
}
truth <- do.call(rbind, rows)
truth <- truth[order(truth$split, truth$setting, truth$seed), ]
write.csv(truth, "truth/datasets.csv", row.names = FALSE)
cat(sprintf("datasets: %d (dev %d, measure %d)\n", nrow(truth), sum(truth$split == "dev"), sum(truth$split == "measure")))
cat(sprintf("median satt %.3f, median catt %.3f\n", median(truth$satt), median(truth$catt)))

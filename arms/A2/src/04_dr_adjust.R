# Doubly robust (AIPW) ATT on top of the saved ps-BART fits (src/03_fit_datasets.R), for one split.
# mu0 is recovered exactly from the saved columns: treated mu0 = y - ite; control mu0 = (ite + y) - ite_mu.
# Writes results/<split>_satt_compare.csv: BART posterior SATT and interval, DR estimate and interval, final answer.
# Final answer (choice made after the dev simulation, see results/report.md): set by FINAL below.
source("src/common.R")
split <- commandArgs(TRUE)[1]
FINAL <- Sys.getenv("FINAL", "dr_wide")
fd <- file.path("data/derived/fits", split)
ids <- sub("_satt\\.csv$", "", list.files(fd, pattern = "_satt\\.csv$"))
cat(split, ": fitted datasets found:", length(ids), "\n")
rows <- lapply(sort(ids), function(id) {
  d <- read_ds(file.path("data/raw", split, paste0(id, ".csv.gz")))
  it <- read.csv(file.path(fd, paste0(id, "_ite.csv"))); s <- read.csv(file.path(fd, paste0(id, "_satt.csv")))
  stopifnot(nrow(it) == nrow(d))
  mu0 <- ifelse(d$z == 1, d$y - it$ite, it$ite + d$y - it$ite_mu)
  dr <- dr_att(d$y, d$z, mu0, it$ps)
  hw <- max(dr$hi - dr$lo, s$ci_high - s$ci_low) / 2
  fin <- switch(FINAL, bart = c(s$estimate, s$ci_low, s$ci_high), dr = c(dr$est, dr$lo, dr$hi),
                dr_wide = c(dr$est, dr$est - hw, dr$est + hw))
  data.frame(dataset_id = id, bart_est = s$estimate, bart_lo = s$ci_low, bart_hi = s$ci_high, dr_est = dr$est,
             dr_se = dr$se, dr_lo = dr$lo, dr_hi = dr$hi, naive = s$naive, n_treated = s$n_treated,
             ps_max_treated = s$ps_max_treated, n_ps_capped = sum(it$ps > 0.95 & d$z == 0), final = FINAL,
             estimate = fin[1], ci_low = fin[2], ci_high = fin[3])
})
r <- do.call(rbind, rows)
write.csv(r, sprintf("results/%s_satt_compare.csv", split), row.names = FALSE)
cat(sprintf("mean |DR - BART| = %.4f; max = %.4f; mean BART width %.3f; mean DR width %.3f\n",
            mean(abs(r$dr_est - r$bart_est)), max(abs(r$dr_est - r$bart_est)),
            mean(r$bart_hi - r$bart_lo), mean(r$dr_hi - r$dr_lo)))

#!/usr/bin/env Rscript
# Reference arms R: no agent (spec decision 8; analysis plan, section 7, sealed in 1d56e67).
#
#   Rscript run_R.R <arm> [--data agent_data/measure] [--out answers] [--limit N]
#     <arm> is R-BART, R-BART-plain or R-OLS.
#
# Reads only the agent data (x_1..x_58, z, y). It never reads truth/ and stops if a file has any other column.
# Writes <out>/<arm>/ in the answer format of TASK.md:
#   satt.csv            dataset_id,estimate,ci_low,ci_high   (written when every dataset is done)
#   ite/<dataset_id>.csv   row,ite
#   rows/<dataset_id>.csv  one finished dataset: the satt.csv row plus seed and seconds (makes the run resumable)
#   run_log.csv, session_info.txt
#
# R-BART (decides P5): bartCause::bartc, estimand "att", BART outcome model, BART propensity score added as a
#   covariate (the package default, the paper's "BART on PScore"), 4 chains; estimate and 95% interval from
#   summary(fit, target = "sate"); individual effects = posterior mean for every row.
# R-BART-plain (exploratory): the same with method.trt = "none" (the paper's "BART").
# R-OLS: lm(y ~ z + all covariates); the coefficient of z and its classical 95% interval; the individual effect is
#   that constant.
# Every other bartc argument is left at the package default. n.threads = 4 only fixes how the 4 chains are run.
# Seeds: MASTER_SEED + the position of the dataset in the sorted list of ids; the same for both BART arms.

MASTER_SEED <- 20261124L
ARMS <- c("R-BART", "R-BART-plain", "R-OLS")

args <- commandArgs(trailingOnly = TRUE)
opt <- function(name, default) {
  i <- match(name, args)
  if (is.na(i)) default else args[i + 1]
}
arm <- args[1]
if (is.na(arm) || !(arm %in% ARMS)) stop("usage: Rscript run_R.R <", paste(ARMS, collapse = "|"), "> [--data DIR] [--out DIR] [--limit N]")
data_dir <- normalizePath(opt("--data", "agent_data/measure"), mustWork = TRUE)
out_root <- opt("--out", "answers")
limit <- as.integer(opt("--limit", "0"))
if (grepl("truth", data_dir, fixed = TRUE)) stop("this script must not read the truth folder: ", data_dir)

out_dir <- file.path(out_root, arm)
dir.create(file.path(out_dir, "ite"), recursive = TRUE, showWarnings = FALSE)
dir.create(file.path(out_dir, "rows"), recursive = TRUE, showWarnings = FALSE)

files <- sort(list.files(data_dir, pattern = "\\.csv\\.gz$"))
ids <- sub("\\.csv\\.gz$", "", files)
seeds <- MASTER_SEED + seq_along(ids)
if (limit > 0) {
  ids <- ids[seq_len(limit)]
  seeds <- seeds[seq_len(limit)]
}
expected_cols <- c(paste0("x_", 1:58), "z", "y")

if (arm != "R-OLS") suppressMessages(library(bartCause))

write_atomic <- function(df, path) {
  tmp <- paste0(path, ".tmp")
  write.table(df, tmp, sep = ",", quote = FALSE, row.names = FALSE)
  if (!file.rename(tmp, path)) stop("cannot write ", path)
}

fit_one <- function(d, seed) {
  x <- d[, paste0("x_", 1:58)]
  if (arm == "R-OLS") {
    m <- lm(y ~ ., data = cbind(y = d$y, z = d$z, x))
    ci <- confint(m, "z", level = 0.95)
    return(list(est = unname(coef(m)["z"]), lo = ci[1, 1], hi = ci[1, 2], ite = rep(unname(coef(m)["z"]), nrow(d))))
  }
  fit <- bartc(response = d$y, treatment = d$z, confounders = x, estimand = "att", method.rsp = "bart",
               method.trt = if (arm == "R-BART") "bart" else "none",
               n.chains = 4L, n.threads = 4L, seed = seed, verbose = FALSE)
  s <- summary(fit, target = "sate")$estimates
  if (nrow(s) != 1 || rownames(s) != "att") stop("unexpected summary: ", paste(rownames(s), collapse = " "))
  list(est = s[1, "estimate"], lo = s[1, "ci.lower"], hi = s[1, "ci.upper"],
       ite = as.numeric(fitted(fit, type = "icate", sample = "all")))
}

for (k in seq_along(ids)) {
  id <- ids[k]
  row_file <- file.path(out_dir, "rows", paste0(id, ".csv"))
  ite_file <- file.path(out_dir, "ite", paste0(id, ".csv"))
  if (file.exists(row_file) && file.exists(ite_file)) next
  t0 <- proc.time()[["elapsed"]]
  d <- read.csv(gzfile(file.path(data_dir, paste0(id, ".csv.gz"))), stringsAsFactors = TRUE)
  if (!identical(names(d), expected_cols)) stop(id, ": unexpected columns")
  r <- fit_one(d, seeds[k])
  if (length(r$ite) != nrow(d) || !all(is.finite(c(r$est, r$lo, r$hi, r$ite)))) stop(id, ": non-finite or misshapen result")
  write_atomic(data.frame(row = seq_len(nrow(d)), ite = r$ite), ite_file)
  secs <- round(proc.time()[["elapsed"]] - t0, 1)
  write_atomic(data.frame(dataset_id = id, estimate = r$est, ci_low = r$lo, ci_high = r$hi, seed = seeds[k], seconds = secs),
               row_file)
  cat(format(Sys.time(), "%H:%M:%S"), arm, k, "/", length(ids), id, secs, "s\n")
}

rows <- do.call(rbind, lapply(ids, function(id)
  read.csv(file.path(out_dir, "rows", paste0(id, ".csv")), colClasses = c(dataset_id = "character"))))
stopifnot(nrow(rows) == length(ids), !anyDuplicated(rows$dataset_id))
write_atomic(rows[, c("dataset_id", "estimate", "ci_low", "ci_high")], file.path(out_dir, "satt.csv"))
write_atomic(rows[, c("dataset_id", "seed", "seconds")], file.path(out_dir, "run_log.csv"))
writeLines(capture.output(sessionInfo()), file.path(out_dir, "session_info.txt"))
cat("done:", arm, nrow(rows), "datasets,", round(sum(rows$seconds)), "s of fitting\n")

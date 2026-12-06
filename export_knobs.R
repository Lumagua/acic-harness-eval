#!/usr/bin/env Rscript
# Writes results/knobs.csv: the design knobs of the 77 ACIC 2016 settings (aciccomp2016::parameters_2016).
# setting = row number, the same numbering as truth/datasets.csv and seeds.json. Reads no data and no truth.
#   Rscript export_knobs.R
suppressPackageStartupMessages(library(aciccomp2016))
k <- parameters_2016
stopifnot(nrow(k) == 77)
out <- data.frame(setting = seq_len(nrow(k)), k, check.names = FALSE)
dir.create("results", showWarnings = FALSE)
write.csv(out, "results/knobs.csv", row.names = FALSE, quote = FALSE)
cat("results/knobs.csv:", nrow(out), "settings; columns:", paste(names(out), collapse = ", "), "\n")
for (v in names(k)) cat(" ", v, ":", paste(names(table(k[[v]])), table(k[[v]]), sep = "=", collapse = "  "), "\n")

# Freeze of the reference arms R (24/11/2026)

The three reference arms of the sealed analysis plan (section 7) were run on the 231 measurement datasets and are
frozen here, **before any score exists** (there is no `scores/` folder). The answers are in `answers/R-BART`,
`answers/R-BART-plain` and `answers/R-OLS`, which git does not track; this folder is what freezes them.

- **Tag:** `r-freeze`, on the commit that adds this folder.
- **Script:** `run_R.R` as committed in `3572fd3`, before the run. It reads only `agent_data/measure` and stops if it
  is given the truth folder.
- **Run by** the control session (Claude Code, `claude-fable-5-2`), at Ludovico's request. No agent chose anything
  inside the arms: the configuration is the one of the plan.

## What is here

| File | Content |
|---|---|
| `SHA256SUMS` | sha256 of every answer file: for each arm, `satt.csv` and the 231 files of `ite/` (696 lines) |
| `<arm>_run_log.csv` | per dataset: the seed and the seconds of fitting |
| `<arm>_session_info.txt` | R's `sessionInfo()` at the end of the run |
| `verify.sh` | checks the hashes, that no other answer file exists, and the format of `TASK.md` |

## The runs

| Arm | Configuration | Started – ended (local) | Fitting time | sha256 of `satt.csv` (first 12) |
|---|---|---|---|---|
| R-OLS | `lm(y ~ z + x_1…x_58)`; coefficient of `z`, classical 95% interval | 15:02 – 15:04 | 73 s | `24dbf25b4d62` |
| R-BART (decides P5) | `bartc`, `estimand = "att"`, BART outcome model, BART propensity score as a covariate, 4 chains; `summary(target = "sate")` | 15:04 – 16:44 | 6,009 s | `e079c62f8630` |
| R-BART-plain (exploratory) | the same with `method.trt = "none"` | 15:04 – 16:27 | 4,982 s | `11d322127b33` |

- Environment: R 4.2.3 (x86_64 build), `bartCause` 1.0-10, `dbarts` 0.9-34, macOS 26.6.2.
- Seeds: 20261124 + the position of the dataset in the sorted list of ids (20261125 … 20261355), the same for both
  BART arms.
- The two BART arms ran at the same time, 4 threads each, under `caffeinate -i`. Neither log has an error or a warning.
  Median fitting time per dataset: 22.4 s (R-BART) and 17.9 s (R-BART-plain).

## Checks, none of which uses the truth

1. **Format** (`check_R_answers.py`, against `TASK.md`): OK for the three arms. 231 rows in `satt.csv`, the ids equal
   to the data files, finite values, `ci_low ≤ ci_high`; 231 individual-effect files with rows 1…n and finite values.
2. **Repeatability.** Before the run, on 2 development files: each arm run twice gives identical files. After the
   run: the first 2 measurement datasets were fitted again for R-BART and R-BART-plain, alone, into a scratch folder;
   the `satt.csv` rows and the individual-effect files are byte-identical to the frozen ones, although the frozen
   run shared the processor with the other arm.
3. **The script refuses the truth folder** (`--data truth` stops with an error).
4. **Plausibility against arm B's frozen answers** (`b-freeze`), answers only:

   | Pair | Correlation of the estimates | Median absolute difference | The same, in B's SE |
   |---|---|---|---|
   | R-BART vs R-BART-plain | 0.9996 | 0.012 | 0.11 |
   | R-BART vs B | 0.9980 | 0.042 | 0.39 |
   | R-BART vs R-OLS | 0.9136 | 0.555 | 4.61 |
   | R-OLS vs B | 0.9135 | 0.542 | 4.38 |

   Median width of the 95% interval, in outcome units: R-BART 0.178, R-BART-plain 0.180, R-OLS 0.469, B 0.442.
   This says that the BART arms and B estimate similar effects and that R-OLS differs from both. It says nothing
   about which is closer to the truth, and it is not a result of the analysis plan.

## How to verify

From the repository root, with a Python that has pandas and numpy:

```bash
PY=python3 bash r_freeze/verify.sh
```

Receipt of this check at the freeze: `logs/verifiche/`, id `r-freeze`.

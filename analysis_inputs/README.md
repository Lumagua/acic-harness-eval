# Inputs of analysis.py that were transcribed by hand

The three files were written on 24/11/2026, before any score existed. The first and the third were checked against
their sources row by row by a second reader, the second by a text search of the sealed files (see `notes.md`, 24/11). `analysis.py` only joins them with the measured numbers.

- `forecasts.csv` — the numeric rows of the agents' sealed forecasts (`predictions/astra.md`, `predictions/fable.md`):
  point value and 80% interval. `key` names the measured quantity (`analysis.observed_quantities`). The probability
  rows are in `forecast_probabilities.csv` (analysis plan, section 5).
  Fable's "extra" row gives each interval length "±50%": the bounds are 0.5 and 1.5 times the point value.
  Fable's row 6 says "C beats B on RMSE by 0.01 SD", written here as C minus B = −0.01.
  The same row also gives "P(C better) = 0.58": a probability, which is in the next file.
- `forecast_probabilities.csv` — the seven probability rows of the two forecasts, with the event each one is about.
  `analysis.py` writes the outcome of the event next to it; one outcome does not confirm or refute a probability.
  Fable's row 7 (a ranking of knobs) has no number and is read against `knob_levels_pooled.csv` in the report.
- `own_validation.csv` — for each harness arm, what its own simulated checks reported for the intervals it delivered:
  the lowest and the highest coverage over its plant cells, and the largest absolute plant bias (in SD of `y(0)`),
  taken from the keyed claims of the arm's frozen `results/claims.jsonl` (analysis plan, section 11).

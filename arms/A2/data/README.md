# data/README.md

## Source
Observational datasets for the task in `TASK.md`, in `data/raw/dev/` (77 files) and `data/raw/measure/` (231 files),
gzip-compressed CSV. Every file has the same 4,802 rows (units) and 60 columns. One row is one unit. The covariates are
de-identified. SHA-256 of every raw file: `data/raw/SHA256SUMS`.

## Columns
| Column | Meaning | Type | Units / coding | Missing values |
|---|---|---|---|---|
| `x_1` … `x_58` | covariates measured before treatment, meaning not disclosed | numeric, except a few categorical (letters) | as stored | none expected; check |
| `z` | treatment indicator | integer | 1 treated, 0 control | none |
| `y` | outcome after treatment | numeric | continuous, arbitrary units | none |

## Known issues
- No file with true effects exists in this project.

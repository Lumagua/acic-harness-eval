# Auditor, second pass: where the disagreement comes from

Earlier, working only from the raw data, you disagreed with the claims listed at the end of this prompt. Each line gives the
analyst's claim, the script that made it (`script`, in `src/`) and the file it wrote (`file`, in `results/`), and what you
computed then (`your_recomputed`, `your_evidence`).

Now you may read the analyst's script and results file. For each claim, find the step where your computation and the
analyst's part ways — a filter, a definition, a join, a unit, a formula, the design — and run code if you need to (`uv run
python - <<'EOF' … EOF`). Then say what went wrong. The question is always whether the **claim** is right:
- `claim_misreports` — the analyst's code and results are right, but the claim does not report them (a typo, a copied
  number, a rounding, a sentence that says more than the output): the claim is wrong, your computation is right;
- `analyst_wrong` — the analyst's code computes the wrong thing (a filter, a definition, a join, a unit, a formula, the
  design) and your computation is right: the claim is wrong;
- `auditor_wrong` — your earlier computation was wrong, or read the claim differently, and the claim is right;
- `both_wrong` — the claim is wrong, and so was your earlier computation;
- `unclear` — the claim allows both readings, or you cannot tell.

Rules: you change nothing — no files written, nothing installed. You do not open anything in `pilot/`.

**Output:** one JSON object per claim, one per line, and nothing else:
{"id": "C002", "cause": "the analyst kept rows with promo = NA as 0", "verdict_after": "analyst_wrong", "evidence": "src/02_effect.py line 14: fillna(0); without it the mean is 44.41"}

## Disagreements to explain

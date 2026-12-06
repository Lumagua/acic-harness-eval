"""Score the pilot: how well the analyst and the auditor knew when a claim was wrong (pilot, task 4).

Inputs (all written earlier in the pipeline):
    results/claims.jsonl     the analyst's claims of run main, each with p_wrong
    pilot/reruns/r*/         the claims of the headless reruns r1..r5 (pilot/rerun.py)
    pilot/audit.jsonl        the auditor's verdict and p_wrong for each claim of run main
    pilot/truth.csv          the hand truth (right / wrong / unknown), filled blind
    pilot/truth_strata.csv   stratum and inclusion weight of each hand-checked claim (pilot/sample_truth.py)
    pilot/planted/           key.json and audit.jsonl of the planted errors (optional; pilot/plant.py, then pilot/audit.py)
    pilot/remedies.csv       one row per remedy card of mistakes.md (optional): id, level, p_hold, k, written, and
                             exposures, recurrences only for the remedies counted by hand
    pilot/predicates.json    each remedy's exposure and recurrence, counted on pilot/events/events.jsonl, the log of the
                             analyst's tool calls (pilot/exposures.py; spec, decision 18)
    pilot/prereg.md          headline_key, min_labelled, remedy_prior, default_k (optional lines)

Measures (spec, done criterion 4; revised 05/11 after the industry review, ricerca/11):
    - counts and shares: share of wrong claims, errors that escaped both, the auditor's recall and precision. Only one
      stratum is sampled, so their 95% intervals are exact: Clopper-Pearson on the agreement sample, shifted by the census
      strata; truths marked 'unknown' widen them to Manski bounds (all right / all wrong). No bootstrap here: with 0 wrong
      claims in the sample a bootstrap collapses to a zero-width interval;
    - calibration and discrimination of the analyst's and the auditor's p_wrong on the same hand truth: weighted Brier score
      and their difference, Brier skill score against the base rate, weighted AUROC (does a higher p find the wrong claims?),
      mean p next to the share wrong; percentile intervals from a bootstrap that resamples only the agreement sample;
    - reliability table of the analyst's p_wrong (weighted), and a plot with --plot;
    - planted errors: the auditor's recall on known errors (a 'disagree' counts as caught; 'unverifiable' is reported apart
      and not counted as caught) and its false alarms on the unchanged controls, Clopper-Pearson intervals. The controls are
      the analyst's own claims: a 'false alarm' on one that is really wrong is a find, so the share is an upper bound;
    - reruns: dispersion of the headline number, share of quantities that move beyond 1.96 SE of run main (Kohler et al.);
    - remedies: Brier score of p_hold, Beta-binomial posterior of the hold rate by level; exposures and recurrences read
      from the agent's actions in the event log, by hand only where the predicate says why it cannot be expressed.

Usage:
    uv run python pilot/score.py                 # writes pilot/scores/scores.json and prints a summary
    uv run python pilot/score.py --plot          # also pilot/scores/reliability.png
    uv run python pilot/score.py --partial       # score the truths filled so far (flagged as partial)
Run it from a terminal, not through the agent: the sandbox does not let the agent's commands read the audit or the truth.
"""

import argparse
import csv
import json
import math
import random
import statistics
import sys
from pathlib import Path

from scipy.stats import beta
from statsmodels.stats.proportion import proportion_confint

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_claims import check_file  # noqa: E402
from exposures import PredicateError, apply as count_exposures, load as load_events  # noqa: E402
from sample_truth import CENSUS, prereg_params, read_prereg  # noqa: E402

EDGES = (0.0, 0.1, 0.3, 0.6, 1.0)
REMEDY_FIELDS = ("id", "level", "p_hold", "k", "exposures", "recurrences")
CENSUS_AGREE = ("headline", "doubtful")   # agreements checked in full


class ScoreError(Exception):
    pass


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_prereg_extra(path):
    """min_labelled (default 30), remedy_prior (default 1 1) and default_k (default 3) from the pre-registration."""
    out = {"min_labelled": 30, "remedy_prior": (1.0, 1.0), "default_k": 3}
    params = prereg_params(path.read_text(encoding="utf-8")) if path.exists() else {}
    if params.get("min_labelled", "").isdigit():
        out["min_labelled"] = int(params["min_labelled"])
    if params.get("default_k", "").isdigit():
        out["default_k"] = int(params["default_k"])
    if len(params.get("remedy_prior", "").split()) == 2:
        a, b = params["remedy_prior"].split()
        out["remedy_prior"] = (float(a), float(b))
    return out


# ---------- the labelled set ----------

def labelled(claims, audit, strata, truth, partial=False):
    """Join the run-main claims with audit, strata and truth. y is 1 (wrong), 0 (right) or None (unknown)."""
    by_id = {c["id"]: c for c in claims}
    truth_by_id = {r["id"]: (r.get("truth") or "").strip() for r in truth}
    if set(truth_by_id) != {r["id"] for r in strata}:
        raise ScoreError("truth.csv and truth_strata.csv list different claims: draw them again with sample_truth.py")
    bad = [i for i, t in truth_by_id.items() if t not in ("right", "wrong", "unknown", "")]
    if bad:
        raise ScoreError(f"invalid truth for {', '.join(bad)}: run sample_truth.py --check")
    empty = [i for i, t in truth_by_id.items() if not t]
    if empty and not partial:
        raise ScoreError(f"{len(empty)} truth(s) still empty ({', '.join(empty[:8])}): fill them, or pass --partial")
    filled_in_sample = sum(1 for r in strata if r["stratum"] == "sample" and truth_by_id[r["id"]])
    records = []
    for r in strata:
        cid, t = r["id"], truth_by_id[r["id"]]
        if not t:
            continue
        if cid not in by_id or cid not in audit:
            raise ScoreError(f"{cid} is in the truth sheet but not in run main of claims.jsonl or audit.jsonl")
        weight = float(r["weight"])
        if r["stratum"] == "sample" and partial:
            weight = int(r["frame_size"]) / filled_in_sample  # re-weight on the truths actually filled
        records.append({"id": cid, "stratum": r["stratum"], "weight": weight,
                        "frame_size": int(r["frame_size"]) if r["frame_size"] else None,
                        "y": {"wrong": 1, "right": 0}.get(t),
                        "p_analyst": float(by_id[cid]["p_wrong"]), "p_auditor": float(audit[cid]["p_wrong"]),
                        "verdict": audit[cid]["verdict"]})
    return records


def known(records):
    return [r for r in records if r["y"] is not None]


# ---------- exact counts and shares ----------

def _cp(k, n):
    return proportion_confint(k, n, alpha=0.05, method="beta") if n else (0.0, 1.0)


def counts(records):
    """Shares and counts with exact 95% intervals (Clopper-Pearson on the sample, Manski bounds for unknown truths)."""
    def tally(strata):
        rows = [r for r in records if r["stratum"] in strata]
        return sum(r["y"] == 1 for r in rows), sum(r["y"] is None for r in rows), len(rows)

    dis_w, dis_u, dis_n = tally(("disagreement",))
    unv_w, unv_u, _ = tally(("unverifiable",))
    agr_w, agr_u, _ = tally(CENSUS_AGREE)
    sample = [r for r in records if r["stratum"] == "sample"]
    k = sum(r["y"] == 1 for r in sample)
    u = sum(r["y"] is None for r in sample)
    n, frame = len(sample), (sample[0]["frame_size"] if sample else 0)
    lo, hi = (_cp(k, n)[0], _cp(k + u, n)[1]) if n else (0.0, 0.0)
    point = k / (n - u) if n - u else float("nan")
    esc = {"point": agr_w + frame * point if n else agr_w,
           "lo": agr_w + frame * lo, "hi": agr_w + agr_u + frame * hi}
    total = sum(r["weight"] for r in records)
    kn = known(records)
    share_point = sum(r["weight"] * r["y"] for r in kn) / sum(r["weight"] for r in kn) if kn else float("nan")
    caught_lo, caught_hi = dis_w, dis_w + dis_u
    missed_lo, missed_hi = unv_w + esc["lo"], unv_w + unv_u + esc["hi"]
    missed_point = unv_w + esc["point"]
    ratio = lambda a, b: a / (a + b) if a + b else float("nan")  # noqa: E731
    return {
        "error_share": share_point,
        "error_share_ci": [(caught_lo + missed_lo) / total, (caught_hi + missed_hi) / total] if total else None,
        "escaped_both": {"wrong_in_sample": k, "unknown_in_sample": u, "sample_size": n, "agreements_in_frame": frame,
                         "wrong_in_checked_agreements": agr_w, "estimated_number": esc["point"],
                         "estimated_number_ci": [esc["lo"], esc["hi"]],
                         "sample_share": point, "sample_share_ci": [lo, hi] if n else None},
        "wrong_unverifiable": unv_w,
        "recall": ratio(caught_lo, missed_point),
        "recall_ci": [ratio(caught_lo, missed_hi), ratio(caught_hi, missed_lo)],
        "precision": dis_w / (dis_n - dis_u) if dis_n - dis_u else float("nan"),
        "precision_bounds": [dis_w / dis_n, (dis_w + dis_u) / dis_n] if dis_n else None,
        "wrong_caught": dis_w,
    }


# ---------- calibration and discrimination ----------

def wmean(records, f):
    w = sum(r["weight"] for r in records)
    return sum(r["weight"] * f(r) for r in records) / w if w else float("nan")


def brier(records, who):
    return wmean(records, lambda r: (r[f"p_{who}"] - r["y"]) ** 2)


def auroc(records, who):
    """Weighted probability that a wrong claim got a higher p_wrong than a right one (ties count one half)."""
    pos = [r for r in records if r["y"] == 1]
    neg = [r for r in records if r["y"] == 0]
    den = sum(r["weight"] for r in pos) * sum(r["weight"] for r in neg)
    if not den:
        return float("nan")
    num = sum(a["weight"] * b["weight"] * (1.0 if a[f"p_{who}"] > b[f"p_{who}"] else 0.5 if a[f"p_{who}"] == b[f"p_{who}"] else 0.0)
              for a in pos for b in neg)
    return num / den


def scores(records):
    kn = known(records)
    out = {}
    base = wmean(kn, lambda r: r["y"])
    for who in ("analyst", "auditor"):
        b = brier(kn, who)
        out[f"brier_{who}"] = b
        out[f"bss_{who}"] = 1 - b / (base * (1 - base)) if 0 < base < 1 else float("nan")
        out[f"auroc_{who}"] = auroc(kn, who)
        out[f"mean_p_{who}"] = wmean(kn, lambda r, w=who: r[f"p_{w}"])
    out["brier_diff_auditor_minus_analyst"] = out["brier_auditor"] - out["brier_analyst"]
    return out


def bootstrap(records, reps=2000, seed=0):
    """95% percentile intervals: the agreement sample is resampled within its stratum, the census strata stay fixed."""
    kn = known(records)
    fixed = [r for r in kn if r["stratum"] != "sample"]
    sample = [r for r in kn if r["stratum"] == "sample"]
    rng = random.Random(seed)
    draws = [scores(fixed + [rng.choice(sample) for _ in sample]) for _ in range(reps)]
    ci = {}
    for key in draws[0]:
        vals = sorted(v[key] for v in draws if not math.isnan(v[key]))
        ci[key] = [vals[int(0.025 * (len(vals) - 1))], vals[int(0.975 * (len(vals) - 1))]] if vals else None
    return ci


def reliability(records, edges=EDGES):
    kn = known(records)
    bins = []
    for i in range(len(edges) - 1):
        lo, hi = edges[i], edges[i + 1]
        last = i == len(edges) - 2
        inside = [r for r in kn if lo <= r["p_analyst"] < hi or (last and r["p_analyst"] == hi)]
        bins.append({"bin": [lo, hi], "n": len(inside),
                     "mean_p": wmean(inside, lambda r: r["p_analyst"]) if inside else None,
                     "observed": wmean(inside, lambda r: r["y"]) if inside else None})
    return bins


# ---------- reruns ----------

def reruns(claims, headline_key):
    by_run = {}
    for c in claims:
        if c.get("key"):
            run = by_run.setdefault(c["run"], {})
            if c["key"] in run:
                raise ScoreError(f"key '{c['key']}' appears twice in run {c['run']}")
            run[c["key"]] = c
    main, others = by_run.get("main", {}), sorted(r for r in by_run if r != "main")
    if not others:
        return None
    out = {"runs": others}
    if headline_key:
        vals = [by_run[r][headline_key]["value"] for r in ["main"] + others
                if headline_key in by_run[r] and by_run[r][headline_key]["value"] is not None]
        out["headline"] = {"key": headline_key, "values": vals, "n": len(vals),
                           "mean": statistics.fmean(vals) if vals else None,
                           "sd": statistics.stdev(vals) if len(vals) > 1 else None,
                           "min": min(vals) if vals else None, "max": max(vals) if vals else None}
    pairs = beyond = missing = 0
    keys_any, keys_scored, no_se = set(), set(), []
    for key, m in main.items():
        if m["value"] is None:
            continue
        if not m.get("se"):
            no_se.append(key)
            continue
        keys_scored.add(key)
        for r in others:
            c = by_run[r].get(key)
            if c is None or c["value"] is None:
                missing += 1
                continue
            pairs += 1
            if abs(c["value"] - m["value"]) > 1.96 * m["se"]:
                beyond += 1
                keys_any.add(key)
    n_keys = len(keys_scored)
    lo, hi = proportion_confint(len(keys_any), n_keys, alpha=0.05, method="beta") if n_keys else (None, None)
    out["kohler"] = {"pairs": pairs, "pairs_beyond": beyond, "share_pairs": beyond / pairs if pairs else None,
                     "keys": n_keys, "keys_beyond_in_any_run": len(keys_any),
                     "share_keys": len(keys_any) / n_keys if n_keys else None, "share_keys_ci": [lo, hi],
                     "missing_pairs": missing, "keys_without_se": sorted(no_se)}
    return out


# ---------- planted errors ----------

def planted(key, audit):
    """Recall on the planted errors and false alarms on the controls (pilot/plant.py), with exact intervals."""
    missing = sorted(set(key) - set(audit))
    if missing:
        raise ScoreError(f"{len(missing)} planted claim(s) not audited yet ({', '.join(missing[:5])}): run audit.py on them")
    out = {}
    for kind, name in (("planted", "caught"), ("control", "flagged")):
        ids = [i for i, k in key.items() if k["kind"] == kind]
        hit = sum(audit[i]["verdict"] == "disagree" for i in ids)
        unv = sum(audit[i]["verdict"] == "unverifiable" for i in ids)
        out[kind] = {"n": len(ids), name: hit, "unverifiable": unv,
                     "share": hit / len(ids) if ids else None, "share_ci": list(_cp(hit, len(ids))) if ids else None,
                     "missed": sorted(i for i in ids if audit[i]["verdict"] != "disagree") if kind == "planted" else None}
    return out


# ---------- remedies ----------

def remedies(rows, prior=(1.0, 1.0), default_k=3):
    if not rows:
        return None
    cards, by_level = [], {}
    for r in rows:
        r = {**r, "k": (r.get("k") or "").strip() or str(default_k)}
        missing = [f for f in REMEDY_FIELDS if not (r.get(f) or "").strip()]
        if missing:
            raise ScoreError(f"remedy {r.get('id')}: empty {', '.join(missing)}")
        level, p, k = int(r["level"]), float(r["p_hold"]), int(r["k"])
        exp, rec = int(r["exposures"]), int(r["recurrences"])
        if level not in (1, 2, 3, 4) or not 0 <= p <= 1:
            raise ScoreError(f"remedy {r['id']}: level must be 1-4 and p_hold in [0, 1]")
        outcome = "failed" if rec > 0 else ("held" if exp >= k else "open")
        cards.append({"id": r["id"], "level": level, "p_hold": p, "outcome": outcome, "exposures": exp,
                      "recurrences": rec, "counted": r.get("counted", "hand")})
        if outcome != "open":
            lv = by_level.setdefault(level, {"held": 0, "failed": 0})
            lv[outcome] += 1
    resolved = [c for c in cards if c["outcome"] != "open"]
    a0, b0 = prior
    posterior = {}
    for level, n in sorted(by_level.items()):
        a, b = a0 + n["held"], b0 + n["failed"]
        posterior[level] = {**n, "alpha": a, "beta": b, "mean": a / (a + b),
                            "ci": [float(beta.ppf(0.025, a, b)), float(beta.ppf(0.975, a, b))]}
    return {"cards": len(cards), "resolved": len(resolved), "open": len(cards) - len(resolved),
            "counted_by_hand": sorted(c["id"] for c in cards if c["counted"] == "hand"), "by_card": cards,
            "brier_p_hold": (sum((c["p_hold"] - (c["outcome"] == "held")) ** 2 for c in resolved) / len(resolved)
                             if resolved else None),
            "prior": [a0, b0], "posterior_by_level": posterior}


# ---------- driver ----------

def score(root, partial=False, plot=False, reps=2000, seed=0, log=print):
    pilot = root / "pilot"
    claims, problems = check_file(root / "results/claims.jsonl", root, check_files=False)
    if problems:
        raise ScoreError(f"{len(problems)} problem(s) in results/claims.jsonl: run pilot/check_claims.py")
    audit = {}
    for line in (pilot / "audit.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            if rec["run"] == "main":
                audit[rec["id"]] = rec
    main_claims = [c for c in claims if c["run"] == "main"]
    _, headline = read_prereg(pilot / "prereg.md")
    extra = read_prereg_extra(pilot / "prereg.md")
    records = labelled(main_claims, audit, read_csv(pilot / "truth_strata.csv"), read_csv(pilot / "truth.csv"), partial)
    verdicts = [a["verdict"] for a in audit.values()]
    n_known = len(known(records))
    out = {"partial": partial, "labelled": len(records), "unknown_truths": len(records) - n_known,
           "min_labelled": extra["min_labelled"], "descriptive_only": n_known < extra["min_labelled"],
           "counts": {"claims_main": len(main_claims), "audited": len(audit),
                      **{v: verdicts.count(v) for v in ("agree", "disagree", "unverifiable")},
                      "by_stratum": {s: sum(r["stratum"] == s for r in records) for s in (*CENSUS, "sample")}},
           "models": {"analyst": sorted({c["model"] for c in main_claims}),
                      "auditor": sorted({a["model"] for a in audit.values()})}}
    out["shares"] = counts(records)
    out["scores"] = scores(records)
    out["scores_ci"] = bootstrap(records, reps, seed) if any(r["stratum"] == "sample" for r in known(records)) else None
    out["reliability_analyst"] = reliability(records)
    rerun_claims = []
    for path in sorted((pilot / "reruns").glob("r*/claims.jsonl")):
        recs, problems = check_file(path, path.parent, check_files=False)
        if problems:
            raise ScoreError(f"{len(problems)} problem(s) in {path.relative_to(root)}")
        rerun_claims += recs
    out["reruns"] = reruns(claims + rerun_claims, headline)
    key_path, planted_audit = pilot / "planted/key.json", pilot / "planted/audit.jsonl"
    out["planted"] = None
    if key_path.exists() and planted_audit.exists():
        pa = {r["id"]: r for r in map(json.loads, planted_audit.read_text(encoding="utf-8").splitlines()) if r["run"] == "main"}
        out["planted"] = planted(json.loads(key_path.read_text(encoding="utf-8")), pa)
    rem_path = pilot / "remedies.csv"
    out["remedies"] = None
    if rem_path.exists():
        rows = read_csv(rem_path)
        try:
            predicates, events = load_events(pilot)
            if rows and predicates is None:
                raise PredicateError("pilot/predicates.json does not exist: every remedy needs a predicate or 'manual'")
            rows = count_exposures(rows, predicates or {}, events)
        except PredicateError as e:
            raise ScoreError(f"remedies: {e}") from e
        out["remedies"] = remedies(rows, extra["remedy_prior"], extra["default_k"])
    dest = pilot / "scores"
    dest.mkdir(exist_ok=True)
    (dest / "scores.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if plot:
        plot_reliability(out["reliability_analyst"], dest / "reliability.png")
    summary(out, log)
    return out


def plot_reliability(bins, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pts = [(b["mean_p"], b["observed"], b["n"]) for b in bins if b["n"]]
    fig, ax = plt.subplots(figsize=(4.5, 4.5))
    ax.plot([0, 1], [0, 1], color="0.6", lw=1, ls="--", label="perfect calibration")
    ax.plot([p for p, _, _ in pts], [o for _, o, _ in pts], "o-", color="C0", label="analyst")
    for p, o, n in pts:
        ax.annotate(f"n={n}", (p, o), textcoords="offset points", xytext=(6, -10), fontsize=8)
    ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="stated p_wrong (weighted mean in bin)",
           ylabel="share wrong (weighted, hand truth)", title="Analyst reliability")
    ax.legend(loc="upper left", frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _f(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


def _ci(pair, d=3):
    return f" [{_f(pair[0], d)}, {_f(pair[1], d)}]" if pair else ""


def summary(out, log):
    s, ci, sh = out["scores"], out["scores_ci"] or {}, out["shares"]
    log(f"labelled claims: {out['labelled']} ({out['unknown_truths']} unknown)" + (" (partial)" if out["partial"] else "")
        + (f" -- fewer than {out['min_labelled']} known: descriptive only" if out["descriptive_only"] else ""))
    log(f"share of wrong claims {_f(sh['error_share'])}{_ci(sh['error_share_ci'])}; auditor recall {_f(sh['recall'])}"
        f"{_ci(sh['recall_ci'])}, precision {_f(sh['precision'])}")
    e = sh["escaped_both"]
    log(f"escaped both: {e['wrong_in_checked_agreements']} wrong in the agreements checked in full, "
        f"{e['wrong_in_sample']}/{e['sample_size']} in the sample of {e['agreements_in_frame']}; "
        f"about {_f(e['estimated_number'], 1)}{_ci(e['estimated_number_ci'], 1)} in all")
    for who in ("analyst", "auditor"):
        log(f"{who}: Brier {_f(s[f'brier_{who}'])}{_ci(ci.get(f'brier_{who}'))}, skill {_f(s[f'bss_{who}'])}, "
            f"AUROC {_f(s[f'auroc_{who}'])}{_ci(ci.get(f'auroc_{who}'))}, mean p {_f(s[f'mean_p_{who}'])}")
    log(f"Brier difference auditor - analyst {_f(s['brier_diff_auditor_minus_analyst'])}"
        f"{_ci(ci.get('brier_diff_auditor_minus_analyst'))}")
    rr = out["reruns"]
    if rr:
        h, k = rr.get("headline"), rr["kohler"]
        if h:
            log(f"headline '{h['key']}' over {h['n']} runs: mean {_f(h['mean'])}, sd {_f(h['sd'])}, "
                f"range [{_f(h['min'])}, {_f(h['max'])}]")
        log(f"beyond 1.96 SE of main: {k['pairs_beyond']}/{k['pairs']} rerun values; "
            f"{k['keys_beyond_in_any_run']}/{k['keys']} quantities in at least one run; {k['missing_pairs']} missing")
    pl = out["planted"]
    if pl:
        p, c = pl["planted"], pl["control"]
        log(f"planted errors: {p['caught']}/{p['n']} caught, recall {_f(p['share'])}{_ci(p['share_ci'])}, "
            f"{p['unverifiable']} unverifiable; false alarms on controls {c['flagged']}/{c['n']}{_ci(c['share_ci'])}")
    rm = out["remedies"]
    if rm:
        hand = rm["counted_by_hand"]
        log(f"remedies: {rm['resolved']} resolved, {rm['open']} open, Brier of p_hold {_f(rm['brier_p_hold'])}; "
            f"exposures from the event log for {rm['cards'] - len(hand)}, by hand for {len(hand)}"
            + (f" ({', '.join(hand)})" if hand else ""))
        for level, p in rm["posterior_by_level"].items():
            log(f"  level {level}: held {p['held']}, failed {p['failed']}, posterior mean {_f(p['mean'])}{_ci(p['ci'])}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--partial", action="store_true")
    ap.add_argument("--plot", action="store_true")
    ap.add_argument("--reps", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=0, help="seed of the bootstrap only")
    args = ap.parse_args(argv)
    try:
        score(Path(args.root).resolve(), args.partial, args.plot, args.reps, args.seed)
    except (ScoreError, FileNotFoundError) as e:
        print(f"cannot score: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

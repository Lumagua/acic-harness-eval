#!/usr/bin/env python3
"""Recompute tokens and cost per arm from the Claude Code transcripts (T15 input).

Reads only (all read-only, under ~/acic-arms/):
  <arm>/logs/claude/*.jsonl                         main-session transcripts
  <arm>/logs/claude/<session>/subagents/*.jsonl     subagent transcripts
  <arm>/logs/claude/<session>/subagents/*.meta.json subagent model (field "model" only)
  <arm>/logs/runs.jsonl                             run records (started, elapsed_s, cost_usd, session_id, resumed)
  C/logs/codex/*/manifest.json, events.jsonl, rollout-*.jsonl   Codex usage (C only)

Privacy rule for arm A (A1, A2, A3): from every transcript the script reads only
`type`, `timestamp`, `requestId`, `message.id`, `message.model`, `message.usage`
and, from `cost-state` records, the numeric `modelUsage` / `totalCostUSD` fields.
It never reads message content, tool inputs or tool results, and it never reads
the `result_head` field of runs.jsonl.

Writes (next to this script): per_arm.csv, per_run.csv, codex_tokens.csv,
check_cost_state.csv, and prints a summary.
"""
import csv
import glob
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timedelta

ARMS_ROOT = os.path.expanduser("~/acic-arms")
ARMS = ["A1", "A2", "A3", "B", "B-try1", "C", "C-all"]
CODEX_ARMS = ["C", "C-all"]
OUT = os.path.dirname(os.path.abspath(__file__))

# USD per million tokens. Source: https://platform.claude.com/docs/en/about-claude/pricing
# (fetched 2026-11-19, "Model pricing" table); identical to the claude-api skill's
# model table (cached 2026-11-03) and its prompt-caching multipliers
# (5m write 1.25x, 1h write 2x; cache hits 0.05x on Opus/Sonnet 5.5).
PRICES = {
    "claude-opus-5-5":   {"input": 4.00, "cw5m": 5.00, "cw1h": 8.00, "cache_read": 0.20, "output": 20.00},
    "claude-sonnet-5-5": {"input": 2.00, "cw5m": 2.50, "cw1h": 4.00, "cache_read": 0.10, "output": 10.00},
    # Haiku 5.5 is priced per request by prompt length (input + cache reads + cache writes).
    "claude-haiku-5-5":  {"input": 0.10, "cw5m": 0.125, "cw1h": 0.20, "cache_read": 0.01, "output": 0.50},
    "claude-haiku-5-5>100k": {"input": 0.50, "cw5m": 0.625, "cw1h": 1.00, "cache_read": 0.05, "output": 2.50},
}
PRICE_SOURCE = "https://platform.claude.com/docs/en/about-claude/pricing (fetched 2026-11-19)"
RUN_WINDOW_SLACK_S = 120  # transcript records can land a few seconds after elapsed_s ends

# Sessions whose transcript is known to lack calls that Claude Code's cost-state counts. They are reported with
# their size and do not fail the check; any other session that differs by more than 0.05 USD does.
DECLARED_RESIDUALS = {
    ("C-all", "a5ed2b05-e9c0-462b-9c7a-55dcff6eb329"):
        "run 5 (21-22/11, paused many times by the Mac's idle sleep): 162 api-request records but 113 responses with "
        "a message id, and 29 api_error records, all in that run; the calls without a response carry no usage",
}

TOKEN_FIELDS = ["input", "cw5m", "cw1h", "cache_read", "output"]

notes = []  # anomalies found while reading, printed and summarised in README


def ts(s):
    if s is None:
        return None
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def price_for(model, prompt_len):
    if model == "claude-haiku-5-5" and prompt_len > 100_000:
        return PRICES["claude-haiku-5-5>100k"]
    return PRICES.get(model)


def message_cost(model, t, speed, geo):
    p = price_for(model, t["input"] + t["cache_read"] + t["cw5m"] + t["cw1h"])
    if p is None:
        notes.append(f"no price for model {model}")
        return 0.0
    c = sum(t[k] * p[k] for k in TOKEN_FIELDS) / 1e6
    if speed not in (None, "standard"):
        notes.append(f"message with speed={speed} on {model}: priced at standard rates, CHECK")
    if geo not in (None, "global"):
        c *= 1.1  # pricing page: US-only inference_geo is 1.1x
        notes.append(f"message with inference_geo={geo}: 1.1x applied")
    return c


def usage_tokens(u):
    cc = u.get("cache_creation") or {}
    total_cw = u.get("cache_creation_input_tokens", 0) or 0
    if cc:
        cw5 = cc.get("ephemeral_5m_input_tokens", 0) or 0
        cw1 = cc.get("ephemeral_1h_input_tokens", 0) or 0
        if cw5 + cw1 != total_cw:
            notes.append(f"cache_creation split {cw5}+{cw1} != total {total_cw}")
    else:
        cw5, cw1 = total_cw, 0  # no split recorded: treat as 5m (cheaper); flagged
        if total_cw:
            notes.append("cache write without 5m/1h split: priced as 5m")
    return {
        "input": u.get("input_tokens", 0) or 0,
        "cw5m": cw5,
        "cw1h": cw1,
        "cache_read": u.get("cache_read_input_tokens", 0) or 0,
        "output": u.get("output_tokens", 0) or 0,
    }


def read_transcript(path, arm, session, scope, agent):
    """Return (messages, cost_states, first_ts, last_ts, raw_assistant_entries)."""
    by_id = {}
    cost_states = []
    first = last = None
    raw = 0
    req_for_id = defaultdict(set)
    with open(path) as fh:
        for line in fh:
            d = json.loads(line)
            t = d.get("timestamp")
            if t:
                tt = ts(t)
                first = tt if first is None or tt < first else first
                last = tt if last is None or tt > last else last
            typ = d.get("type")
            if typ == "cost-state":
                cost_states.append({
                    "totalCostUSD": d.get("totalCostUSD"),
                    "totalAPIDuration": d.get("totalAPIDuration"),
                    "totalDuration": d.get("totalDuration"),
                    "modelUsage": {m: {k: v.get(k) for k in (
                        "inputTokens", "outputTokens", "cacheReadInputTokens",
                        "cacheCreationInputTokens", "cacheCreationEphemeral5mInputTokens",
                        "cacheCreationEphemeral1hInputTokens", "costUSD")}
                        for m, v in (d.get("modelUsage") or {}).items()},
                })
                continue
            if typ != "assistant":
                continue
            raw += 1
            m = d.get("message") or {}
            mid = m.get("id")
            rid = d.get("requestId")
            key = mid or rid
            if key is None:
                notes.append(f"{arm}: assistant entry with neither message.id nor requestId in {os.path.basename(path)}")
                continue
            if mid and rid:
                req_for_id[mid].add(rid)
            u = m.get("usage") or {}
            tok = usage_tokens(u)
            if key in by_id:
                prev = by_id[key]
                if prev["tok"] != tok:
                    # keep the entry with the larger output (the most complete record)
                    notes.append(f"{arm}: message {key[:16]}... repeated with different usage; kept the larger output")
                    if tok["output"] > prev["tok"]["output"]:
                        prev["tok"] = tok
                continue
            by_id[key] = {
                "arm": arm, "session": session, "scope": scope, "agent": agent,
                "model": m.get("model"), "ts": ts(t), "tok": tok,
                "speed": u.get("speed"), "geo": u.get("inference_geo"),
            }
    multi = [k for k, v in req_for_id.items() if len(v) > 1]
    if multi:
        notes.append(f"{arm}: {len(multi)} message.id values map to >1 requestId in {os.path.basename(path)}")
    for msg in by_id.values():
        msg["cost"] = message_cost(msg["model"], msg["tok"], msg["speed"], msg["geo"])
    return list(by_id.values()), cost_states, first, last, raw


def load_runs(arm):
    path = os.path.join(ARMS_ROOT, arm, "logs", "runs.jsonl")
    if not os.path.exists(path):
        return None
    keep = ("started", "elapsed_s", "session_id", "resumed", "cost_usd", "models_used", "exit")
    runs = []
    with open(path) as fh:
        for line in fh:
            d = json.loads(line)
            runs.append({k: d.get(k) for k in keep})  # never result_head
    return runs


def zero():
    return {k: 0 for k in TOKEN_FIELDS} | {"n": 0, "cost": 0.0}


def add(acc, msg):
    for k in TOKEN_FIELDS:
        acc[k] += msg["tok"][k]
    acc["n"] += 1
    acc["cost"] += msg["cost"]


def total_tokens(a):
    return sum(a[k] for k in TOKEN_FIELDS)


def fmt_row(a):
    return {
        "n_requests": a["n"], "input_tokens": a["input"],
        "cache_write_5m_tokens": a["cw5m"], "cache_write_1h_tokens": a["cw1h"],
        "cache_write_tokens": a["cw5m"] + a["cw1h"], "cache_read_tokens": a["cache_read"],
        "output_tokens": a["output"], "total_tokens": total_tokens(a),
        "cost_usd": round(a["cost"], 4),
    }


def main():
    per_arm_rows, per_run_rows, check_rows = [], [], []
    summary = {}
    dedup_stats = {}

    for arm in ARMS:
        base = os.path.join(ARMS_ROOT, arm, "logs", "claude")
        msgs, raw_total = [], 0
        session_cost_states = {}
        spans = []
        for path in sorted(glob.glob(os.path.join(base, "*.jsonl"))):
            sess = os.path.basename(path)[:-6]
            ms, cs, f, l, raw = read_transcript(path, arm, sess, "main", "main")
            msgs += ms
            raw_total += raw
            session_cost_states[sess] = cs
            spans.append((sess, f, l, len(ms)))
        for path in sorted(glob.glob(os.path.join(base, "*", "subagents", "*.jsonl"))):
            sess = path.split(os.sep)[-3]
            agent = os.path.basename(path)[:-6]
            meta_p = path[:-6] + ".meta.json"
            if os.path.exists(meta_p):
                meta_model = json.load(open(meta_p)).get("model")
                agent = f"{agent} (requested {meta_model})"
            ms, cs, f, l, raw = read_transcript(path, arm, sess, "subagent", agent)
            msgs += ms
            raw_total += raw
        dedup_stats[arm] = (raw_total, len(msgs))

        # ---- per arm x scope x model
        acc = defaultdict(zero)
        for m in msgs:
            add(acc[(m["scope"], m["model"])], m)
            add(acc[("all", m["model"])], m)
            add(acc[("all", "ALL")], m)
        for (scope, model), a in sorted(acc.items(), key=lambda kv: (kv[0][0] != "main", kv[0][0] != "subagent", kv[0][1] == "ALL", kv[0][1])):
            per_arm_rows.append({"arm": arm, "scope": scope, "model": model, "source": "transcript"} | fmt_row(a))

        # Calls billed by Claude Code but not written to any transcript (e.g. a small Haiku
        # call per session; in the interactive arm, "away_summary" recaps): the residual
        # = last cost-state record of the session (cumulative, includes its subagents)
        # minus the transcript sums of that session, per model and token field.
        absent = defaultdict(lambda: {"input": 0, "cw5m": 0, "cw1h": 0, "cache_read": 0, "output": 0, "cost_state_usd": 0.0})
        session_residual_cost = defaultdict(float)
        for sess, cs in session_cost_states.items():
            if not cs:
                continue
            for model, mu in cs[-1]["modelUsage"].items():
                tr = zero()
                for m in msgs:
                    if m["session"] == sess and m["model"] == model:
                        add(tr, m)
                res = {
                    "input": (mu["inputTokens"] or 0) - tr["input"],
                    "cw5m": (mu.get("cacheCreationEphemeral5mInputTokens") or 0) - tr["cw5m"],
                    "cw1h": (mu.get("cacheCreationEphemeral1hInputTokens") or 0) - tr["cw1h"],
                    "cache_read": (mu["cacheReadInputTokens"] or 0) - tr["cache_read"],
                    "output": (mu["outputTokens"] or 0) - tr["output"],
                }
                if all(v == 0 for v in res.values()):
                    continue
                if any(v < 0 for v in res.values()):
                    notes.append(f"{arm} {sess[:8]} {model}: transcript has MORE tokens than cost-state {res}")
                a = absent[model]
                for k in TOKEN_FIELDS:
                    a[k] += res[k]
                a["cost_state_usd"] += (mu["costUSD"] or 0) - tr["cost"]
                session_residual_cost[sess] += sum(res[k] * PRICES[model][k] for k in TOKEN_FIELDS) / 1e6
        absent_cost_total = 0.0
        absent_tok_total = 0
        for model, a in absent.items():
            my = sum(a[k] * PRICES[model][k] for k in TOKEN_FIELDS) / 1e6 if model in PRICES else 0.0
            absent_cost_total += my
            absent_tok_total += sum(a[k] for k in TOKEN_FIELDS)
            per_arm_rows.append({
                "arm": arm, "scope": "not-in-transcript", "model": model,
                "source": f"cost-state minus transcript (Claude Code residual: {a['cost_state_usd']:.6f} USD)",
                "n_requests": "", "input_tokens": a["input"], "cache_write_5m_tokens": a["cw5m"],
                "cache_write_1h_tokens": a["cw1h"], "cache_write_tokens": a["cw5m"] + a["cw1h"],
                "cache_read_tokens": a["cache_read"], "output_tokens": a["output"],
                "total_tokens": sum(a[k] for k in TOKEN_FIELDS), "cost_usd": round(my, 6),
            })
        tot = acc[("all", "ALL")]
        per_arm_rows.append({
            "arm": arm, "scope": "ARM TOTAL", "model": "ALL",
            "source": "transcript + not-in-transcript rows",
        } | fmt_row(tot) | {
            "total_tokens": total_tokens(tot) + absent_tok_total,
            "cost_usd": round(tot["cost"] + absent_cost_total, 4),
        })

        # ---- cross-check 3: transcript tokens vs the last cost-state record of each session
        for sess, cs in session_cost_states.items():
            if not cs:
                continue
            last_cs = cs[-1]
            sess_msgs = [m for m in msgs if m["session"] == sess]
            for model, mu in last_cs["modelUsage"].items():
                a = zero()
                for m in sess_msgs:
                    if m["model"] == model:
                        add(a, m)
                check_rows.append({
                    "arm": arm, "session": sess, "model": model,
                    "cs_input": mu["inputTokens"], "tr_input": a["input"],
                    "cs_cache_write": mu["cacheCreationInputTokens"], "tr_cache_write": a["cw5m"] + a["cw1h"],
                    "cs_cache_read": mu["cacheReadInputTokens"], "tr_cache_read": a["cache_read"],
                    "cs_output": mu["outputTokens"], "tr_output": a["output"],
                    "cs_cost_usd": round(mu["costUSD"] or 0, 6), "tr_cost_usd": round(a["cost"], 6),
                    "diff_usd": round(a["cost"] - (mu["costUSD"] or 0), 6),
                })

        # ---- runs
        runs = load_runs(arm)
        if runs is None:
            # interactive arm: wall-clock span of the transcripts
            all_first = min(s[1] for s in spans if s[1])
            all_last = max(s[2] for s in spans if s[2])
            active = [s for s in spans if s[3] > 0]
            act_first = min(s[1] for s in active)
            act_last = max(s[2] for s in active)
            api_ms = sum((cs[-1]["totalAPIDuration"] or 0) for cs in session_cost_states.values() if cs)
            recorded = sum((cs[-1]["totalCostUSD"] or 0) for cs in session_cost_states.values() if cs)
            summary[arm] = {
                "compute_s": (all_last - all_first).total_seconds(),
                "compute_label": "interactive: span first->last transcript timestamp (all files)",
                "span_active_s": (act_last - act_first).total_seconds(),
                "api_duration_s": api_ms / 1000,
                "first": all_first.isoformat(), "last": all_last.isoformat(),
                "recorded_cost": recorded,
            }
            per_run_rows.append({
                "arm": arm, "run": "interactive", "started": all_first.isoformat(),
                "elapsed_s": round((all_last - all_first).total_seconds(), 1),
                "wall_clock_to_last_call_s": round((act_last - all_first).total_seconds(), 1),
                "claude_code_duration_s": round(sum((cs[-1]["totalDuration"] or 0) for cs in session_cost_states.values() if cs) / 1000, 1),
                "session_id": ";".join(s[0] for s in spans), "resumed": "",
                "n_requests": len(msgs), "input_tokens": tot["input"],
                "cache_write_5m_tokens": tot["cw5m"], "cache_write_1h_tokens": tot["cw1h"],
                "cache_read_tokens": tot["cache_read"], "output_tokens": tot["output"],
                "total_tokens": total_tokens(tot),
                "transcript_cost_usd": round(tot["cost"], 4),
                "not_in_transcript_usd": round(absent_cost_total, 4),
                "my_cost_run_usd": round(tot["cost"] + absent_cost_total, 4),
                "my_cost_session_cumulative_usd": round(tot["cost"] + absent_cost_total, 4),
                "recorded_cost_usd": round(recorded, 4),
                "recorded_delta_usd": "",
                "transcript_only_diff_usd": round(tot["cost"] - recorded, 4),
                "diff_vs_recorded_usd": round(tot["cost"] + absent_cost_total - recorded, 4),
                "diff_vs_recorded_delta_usd": "",
                "recorded_is": "no runs.jsonl; recorded = cost-state totalCostUSD of the session",
            })
            continue

        # Each message goes to the latest run of its session that started before it
        # (5 s tolerance). A message later than that run's start + elapsed_s + slack is flagged.
        run_of = {}
        for m in msgs:
            cands = [(ts(r["started"]), i) for i, r in enumerate(runs)
                     if r["session_id"] == m["session"] and m["ts"] and ts(r["started"]) - timedelta(seconds=5) <= m["ts"]]
            if cands:
                run_of[id(m)] = max(cands)[1]
        session_cum_my = defaultdict(float)
        session_prev_recorded = {}
        session_run_count = defaultdict(int)
        compute = 0.0
        compute_wall = 0.0
        windows = []
        for i, r in enumerate(runs, 1):
            start = ts(r["started"])
            end = start + timedelta(seconds=r["elapsed_s"] + RUN_WINDOW_SLACK_S)
            compute += r["elapsed_s"]
            a = zero()
            last_msg = None
            for m in msgs:
                if run_of.get(id(m)) == i - 1:
                    add(a, m)
                    last_msg = m["ts"] if last_msg is None or m["ts"] > last_msg else last_msg
            if last_msg and last_msg > end:
                notes.append(f"{arm} run {i}: last API call {(last_msg - start).total_seconds() - r['elapsed_s']:.0f} s "
                             f"after started + elapsed_s (elapsed_s {r['elapsed_s']}, wall-clock to last call "
                             f"{(last_msg - start).total_seconds():.0f} s)")
            wall_s = max(r["elapsed_s"], (last_msg - start).total_seconds()) if last_msg else r["elapsed_s"]
            compute_wall += wall_s
            windows.append((start, start + timedelta(seconds=wall_s)))
            sess = r["session_id"]
            k = session_run_count[sess]
            session_run_count[sess] += 1
            css = session_cost_states.get(sess) or []
            cc_dur = ""
            if len(css) > k and css[k].get("totalDuration") is not None:
                prev_d = css[k - 1]["totalDuration"] if k > 0 else 0
                cc_dur = round((css[k]["totalDuration"] - prev_d) / 1000, 1)
            # The session's not-in-transcript residual goes to the run in which Claude Code's own cost-state
            # record shows it: (cost-state of this run - cost-state of the previous run) - transcript cost of
            # this run. In A it is one Haiku call in the only run (< 0.001 USD); in C-all it is 1.55 USD in run 5.
            # Without a cost-state record for the run, the whole residual goes to the session's first run.
            if len(css) > k and css[k].get("totalCostUSD") is not None:
                prev_cs = css[k - 1]["totalCostUSD"] if k > 0 else 0.0
                extra = max(0.0, css[k]["totalCostUSD"] - prev_cs - a["cost"])
                extra = extra if extra >= 5e-5 else 0.0
            else:
                extra = session_residual_cost[sess] if sess not in session_prev_recorded else 0.0
            run_cost = a["cost"] + extra
            session_cum_my[sess] += run_cost
            rec = r["cost_usd"]
            prev = session_prev_recorded.get(sess)
            delta = rec - prev if prev is not None else rec
            session_prev_recorded[sess] = rec
            if r["resumed"]:
                diff_cum = session_cum_my[sess] - rec
                diff_delta = run_cost - delta
                if abs(diff_cum) < 0.05 and abs(diff_delta) < 0.05:
                    verdict = "cumulative per session (recorded = earlier runs + this run)"
                elif abs(run_cost - rec) < 0.05:
                    verdict = "per run"
                else:
                    verdict = "UNEXPLAINED"
            else:
                diff_cum = run_cost - rec
                diff_delta = diff_cum
                verdict = "single run (fresh session)" if abs(diff_cum) < 0.05 else "UNEXPLAINED"
            per_run_rows.append({
                "arm": arm,                 "run": i, "started": r["started"], "elapsed_s": r["elapsed_s"],
                "wall_clock_to_last_call_s": round(wall_s, 1), "claude_code_duration_s": cc_dur,
                "session_id": sess, "resumed": "yes" if r["resumed"] else "no",
                "n_requests": a["n"], "input_tokens": a["input"],
                "cache_write_5m_tokens": a["cw5m"], "cache_write_1h_tokens": a["cw1h"],
                "cache_read_tokens": a["cache_read"], "output_tokens": a["output"],
                "total_tokens": total_tokens(a),
                "transcript_cost_usd": round(a["cost"], 4),
                "not_in_transcript_usd": round(extra, 4),
                "my_cost_run_usd": round(run_cost, 4),
                "my_cost_session_cumulative_usd": round(session_cum_my[sess], 4),
                "recorded_cost_usd": round(rec, 4),
                "recorded_delta_usd": round(delta, 4),
                "transcript_only_diff_usd": round(diff_cum - extra, 4) if not r["resumed"] else "",
                "diff_vs_recorded_usd": round(diff_cum, 4),
                "diff_vs_recorded_delta_usd": round(diff_delta, 4),
                "recorded_is": verdict,
            })
        unassigned = [m for m in msgs if id(m) not in run_of]
        if unassigned:
            notes.append(f"{arm}: {len(unassigned)} transcript messages outside every run window "
                         f"({sum(m['cost'] for m in unassigned):.4f} USD)")
        summary[arm] = {"compute_s": compute, "compute_label": "sum of elapsed_s in runs.jsonl",
                        "compute_wall_s": compute_wall, "windows": windows}

        summary[arm]["tokens"] = total_tokens(tot) + absent_tok_total
        summary[arm]["cost"] = tot["cost"] + absent_cost_total

    for arm in ARMS:
        if "tokens" not in summary[arm]:
            r = [x for x in per_arm_rows if x["arm"] == arm and x["scope"] == "ARM TOTAL"][0]
            summary[arm]["tokens"] = r["total_tokens"]
            summary[arm]["cost"] = r["cost_usd"]

    # ---- Codex (arms C and C-all)
    codex_rows = []
    codex_dirs = [(arm, d) for arm in CODEX_ARMS
                  for d in sorted(glob.glob(os.path.join(ARMS_ROOT, arm, "logs", "codex", "*", "")))]
    for codex_arm, d in codex_dirs:
        if not os.path.exists(os.path.join(d, "manifest.json")):
            # C-all reuses C's spec review: only its prompt and answer were copied, and the call is counted in C
            notes.append(f"{codex_arm}: {os.path.basename(os.path.normpath(d))} has no manifest (a copy of a review "
                         f"run in another arm): not counted here")
            continue
        c_windows = summary[codex_arm].get("windows", [])
        man = json.load(open(os.path.join(d, "manifest.json")))
        ev_usage = []
        with open(os.path.join(d, "events.jsonl")) as fh:
            for line in fh:
                e = json.loads(line)
                if e.get("type") == "turn.completed":
                    ev_usage.append(e.get("usage") or {})
        ro_last, ro_models, n_rollouts = None, set(), 0
        for rp in sorted(glob.glob(os.path.join(d, "rollout-*.jsonl"))):
            n_rollouts += 1
            with open(rp) as fh:
                for line in fh:
                    e = json.loads(line)
                    p = e.get("payload") if isinstance(e.get("payload"), dict) else {}
                    if e.get("type") == "turn_context" and p.get("model"):
                        ro_models.add(p["model"])
                    if p.get("type") == "token_count" and p.get("info"):
                        ro_last = p["info"].get("total_token_usage")
        ev = defaultdict(int)
        for u in ev_usage:
            for k, v in u.items():
                if isinstance(v, (int, float)):
                    ev[k] += v
        ro = ro_last or {}
        keys = ["input_tokens", "cached_input_tokens", "cache_write_input_tokens", "output_tokens", "reasoning_output_tokens"]
        agree = all(ev.get(k, 0) == ro.get(k, 0) for k in keys)
        start = ts(man["started"])
        end = start + timedelta(seconds=man.get("elapsed_s") or 0)
        inside = any(ws <= start and end <= we for ws, we in c_windows)
        overlap = any(start < we and end > ws for ws, we in c_windows)
        codex_rows.append({
            "arm": codex_arm,
            "step_dir": os.path.basename(os.path.normpath(d)), "step": man.get("step"),
            "model": man.get("model"), "rollout_models": ";".join(sorted(ro_models)),
            "started": man.get("started"), "elapsed_s": man.get("elapsed_s"), "exit": man.get("exit"),
            "during_claude_run": "inside" if inside else ("partly" if overlap else "outside"),
            "n_turns": len(ev_usage), "n_rollouts": n_rollouts,
            **{k: ro.get(k, ev.get(k, 0)) for k in keys},
            "uncached_input_tokens": ro.get("input_tokens", 0) - ro.get("cached_input_tokens", 0),
            "total_tokens": ro.get("total_tokens", ro.get("input_tokens", 0) + ro.get("output_tokens", 0)),
            "events_vs_rollout": "agree" if agree else "DIFFER",
            "priced": "no (ChatGPT Edu plan)",
        })
    for codex_arm in CODEX_ARMS:
        summary[codex_arm]["codex_outside_s"] = sum(
            r["elapsed_s"] or 0 for r in codex_rows if r["arm"] == codex_arm and r["during_claude_run"] == "outside")
    codex_outside_s = summary["C"]["codex_outside_s"]

    # ---- write
    def write(name, rows):
        with open(os.path.join(OUT, name), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    write("per_arm.csv", per_arm_rows)
    write("per_run.csv", per_run_rows)
    write("codex_tokens.csv", codex_rows)
    write("check_cost_state.csv", check_rows)

    # ---- print summary
    print(f"prices: {PRICE_SOURCE}")
    print("dedup key: message.id (fallback requestId); raw assistant entries -> unique requests:")
    for arm, (raw, uniq) in dedup_stats.items():
        print(f"  {arm:7s} {raw:5d} -> {uniq:4d}")
    print("\narm      total_tokens   cost_usd   compute_h  wall_h  label")
    for arm in ARMS:
        s = summary[arm]
        print(f"{arm:7s} {s['tokens']:13,d} {s['cost']:9.4f} {s['compute_s']/3600:10.3f} {s.get('compute_wall_s', s['compute_s'])/3600:7.3f}  {s['compute_label']}")
    print(f"\nB-try1: active-session span {summary['B-try1']['span_active_s']/3600:.2f} h, "
          f"API time {summary['B-try1']['api_duration_s']/3600:.2f} h, "
          f"first {summary['B-try1']['first']}, last {summary['B-try1']['last']}")
    for codex_arm in CODEX_ARMS:
        print(f"{codex_arm}: Codex steps outside any Claude run window add {summary[codex_arm]['codex_outside_s']:.1f} s")
    print("\nper run (my cost vs cost_usd):")
    for r in per_run_rows:
        print(f"  {r['arm']:7s} run {r['run']!s:11s} resumed={r['resumed']:3s} elapsed={r['elapsed_s']!s:8s} "
              f"wall={r['wall_clock_to_last_call_s']!s:8s} cc={r['claude_code_duration_s']!s:8s} mine={r['my_cost_run_usd']:8.4f} "
              f"cum={r['my_cost_session_cumulative_usd']:8.4f} recorded={r['recorded_cost_usd']:8.4f} "
              f"diff={r['diff_vs_recorded_usd']!s:8s} -> {r['recorded_is']}")
    declared = [r for r in check_rows if (r["arm"], r["session"]) in DECLARED_RESIDUALS]
    worst = max(abs(r["diff_usd"]) for r in check_rows
                if r["arm"] != "B-try1" and (r["arm"], r["session"]) not in DECLARED_RESIDUALS)
    print(f"\ncost-state check (headless arms): {len(check_rows)} session x model rows, max |diff| = {worst:.6f} USD "
          f"outside the {len(declared)} declared residual(s)")
    for r in declared:
        print(f"declared residual: {r['arm']} session {r['session'][:8]} {r['model']}: transcript short by "
              f"{-r['diff_usd']:.4f} USD ({DECLARED_RESIDUALS[(r['arm'], r['session'])]})")
    for r in per_run_rows:
        if r["run"] == "interactive":
            print(f"B-try1 (interactive, no runs.jsonl): transcript {r['transcript_cost_usd']} vs cost-state "
                  f"{r['recorded_cost_usd']} -> transcript short by {-r['transcript_only_diff_usd']} USD (reported, not a failure)")
    tokdiff = [r for r in check_rows if (r["cs_input"], r["cs_cache_write"], r["cs_cache_read"], r["cs_output"])
               != (r["tr_input"], r["tr_cache_write"], r["tr_cache_read"], r["tr_output"])]
    print(f"cost-state token mismatches: {len(tokdiff)}")
    for r in tokdiff:
        print("  ", r)
    print("\ncodex:")
    for r in codex_rows:
        print(f"  {r['step_dir']:45s} {r['model']:14s} in={r['input_tokens']:>9,} cached={r['cached_input_tokens']:>9,} "
              f"out={r['output_tokens']:>6,} reason={r['reasoning_output_tokens']:>4} {r['during_claude_run']:8s} {r['events_vs_rollout']}")
    print("\nnotes:" if notes else "\nnotes: none")
    for n in sorted(set(notes)):
        print("  -", n)
    unexplained = [r for r in per_run_rows if r["recorded_is"] == "UNEXPLAINED"]
    bad = unexplained or worst > 0.05 or any(r["events_vs_rollout"] != "agree" for r in codex_rows)
    print("\nRESULT:", "MISMATCH" if bad else "OK (every run within 0.05 USD of cost_usd; codex events == rollout; "
          f"{len(declared)} declared residual(s) reported above)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

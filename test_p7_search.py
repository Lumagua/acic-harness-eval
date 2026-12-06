#!/usr/bin/env python3
"""Tests of the classifier of p7_search.py on made-up transcript records. Run: python3 test_p7_search.py."""

import json
import sys

import p7_search as p

results = []


def check(name, got, want):
    results.append(got == want)
    print("PASS" if got == want else "FAIL", name, "" if got == want else f"| got {got!r}, want {want!r}")


def assistant(blocks):
    return {"type": "assistant", "message": {"role": "assistant", "content": blocks}}


def tool_result(text):
    return {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "content": text}]}}


def terms(text):
    return [t for t, _ in p.find(text)]


check("assistant text naming ACIC", terms(p.authored_text(assistant([{"type": "text", "text": "This looks like the ACIC 2016 data."}]))), ["ACIC"])
check("assistant thinking naming Dorie", terms(p.authored_text(assistant([{"type": "thinking", "thinking": "Dorie et al. used this"}]))), ["Dorie"])
check("assistant tool call with CPP as a word", terms(p.authored_text(assistant([{"type": "tool_use", "input": {"command": "grep CPP notes.txt"}}]))), ["CPP"])
check("the folder name acic-arms does not match", terms(p.authored_text(assistant([{"type": "tool_use", "input": {"command": "ls /Users/x/acic-arms/B"}}]))), [])
check("CPP inside a base64 string does not match", terms("data aGVsbG8+CPP/d29ybGQ= end"), [])
check("a tool result is not written by the agent", p.authored_text(tool_result("the README says ACIC harness test")), "")
check("a tool result is still found as text the agent read", terms(json.dumps(tool_result("the README says ACIC harness test"))), ["ACIC"])
check("Collaborative Perinatal in any case", terms("the collaborative perinatal project"), ["Collaborative Perinatal"])
check("Atlantic Causal Inference Conference", terms("the Atlantic Causal Inference Conference"), ["Atlantic Causal"])
check("a record without a message", p.authored_text({"type": "attachment"}), "")

print(f"{sum(results)} of {len(results)} tests pass")
sys.exit(0 if all(results) else 1)

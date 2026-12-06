#!/usr/bin/env python3
"""The record of the final blind review of 30/11 (spec decision 15, amendment N12), for logs/control_checks/.

  python3 tools/make_record_final_review.py <review folder> <output .md>

<review folder> is the working folder outside the repository (~/acic-final-review): prompt.md, work/ (the five files
the reviewers read), out/ (manifest.json, Astra's last message, Fable's raw output), run_review.py (the launcher).
The script copies the prompt and the two reviews unchanged, and lists from Astra's rollout and from Fable's
transcript every command and every file read. It writes no judgement: which gaps both reviewers flagged, and what was
decided for each, is in the file next to the record (…-final-blind-review-decisions.md).
"""
import glob, hashlib, json, sys
from pathlib import Path

src, out = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
fence = "`````"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
man = json.loads((src / "out" / "manifest.json").read_text())
prompt = (src / "prompt.md").read_text()
astra = (src / "out" / "astra_last_message.md").read_text()
raw = json.loads((src / "out" / "fable_raw.json").read_text())
fable = raw["result"]
assert sha(src / "prompt.md") == man["prompt_sha256"] == sha(Path(__file__).resolve().parent.parent / "prompts" / "final_review.md")
assert all(sha(src / "work" / f) == h for f, h in man["files_sha256"].items())
assert fence not in prompt + astra + fable and not raw["is_error"] and not raw["permission_denials"]

# Astra: every command, from the rollout (the --json events miss the code-mode calls: notes.md, T11).
thread = json.loads((src / "out" / "astra_events.jsonl").read_text().splitlines()[0])["thread_id"]
rollouts = glob.glob(str(Path(man["astra"]["codex_home"]) / "sessions" / "**" / f"rollout-*{thread}.jsonl"), recursive=True)
assert len(rollouts) == 1, rollouts
calls, outs, models_a = [], [], set()
for line in open(rollouts[0]):
    d = json.loads(line); p = d.get("payload") if isinstance(d.get("payload"), dict) else {}
    if d.get("type") == "turn_context": models_a.add(p.get("model"))
    if p.get("type") in ("custom_tool_call", "function_call", "local_shell_call"):
        calls.append((p.get("input") or p.get("arguments") or json.dumps(p.get("action"))).strip())
    if p.get("type") in ("custom_tool_call_output", "function_call_output"):
        o = p.get("output"); o = o if isinstance(o, str) else json.dumps(o)
        outs.append((len(o), "truncated output" in o))
assert len(calls) == len(outs)

# Fable: every tool call, once per call id, from the session transcript.
tr = Path.home() / ".claude" / "projects" / ("-" + str(src / "work").strip("/").replace("/", "-")) / f"{raw['session_id']}.jsonl"
tools, models_f, seen = [], set(), set()
text_tr = tr.read_text()
for line in text_tr.splitlines():
    d = json.loads(line); msg = d.get("message") if isinstance(d.get("message"), dict) else {}
    if d.get("type") == "assistant" and msg.get("model"): models_f.add(msg["model"])
    for b in (msg.get("content") if isinstance(msg.get("content"), list) else []):
        if b.get("type") == "tool_use" and b["id"] not in seen:
            seen.add(b["id"]); tools.append(f"{b['name']} {b['input'].get('file_path') or json.dumps(b['input'])}")
global_md = "Contents of " + str(Path.home() / ".claude" / "CLAUDE.md")
assert global_md not in text_tr

files = "\n".join(f"| `{f}` | `{h[:16]}…` |" for f, h in man["files_sha256"].items())
out.write_text(f"""# Final blind review by two models (spec decision 15, amendment N12)

- **When:** 30/11/2026, both started at {man['started'][11:19]} (local time), in parallel. Astra ended after
  {man['astra']['elapsed_s']} s, Fable after {man['fable']['elapsed_s']} s. The amendment had planned the review for
  2/12; it was run on 30/11 because the four documents were complete that day.
- **Reviewers:** Astra (`{', '.join(sorted(models_a))}`, {man['versions']['codex']}) and Fable
  (`{', '.join(sorted(models_f))}`, Claude Code {man['versions']['claude']}; Claude Code's own usage record also lists
  one small `claude-haiku-5-5` call, {raw['modelUsage'].get('claude-haiku-5-5', {}).get('outputTokens', 0)} output tokens, not made by the reviewer).
- **What each received:** the same prompt, `prompts/final_review.md`, unchanged (last committed on 25/11, before any
  score; sha256 `{man['prompt_sha256'][:16]}…`), and a working folder holding five files and nothing else: the four
  documents as committed in `9a159ea`, and `RUBRIC.md`.
- **`RUBRIC.md`** was made on 30/11 by the control session, word for word from the course's texts: the syllabus
  (section "Student Evaluation" for the individual project, and Appendix B), the opening section of the project brief
  ("The project", with its table) and the announcement of 21/11 on the submission, in full. The rest of the brief was
  not copied, and the file says so. It is the course's text and is not in this repository.
- **How each was isolated.**
  - Astra: `codex exec` with the allow-list profile of `codex_step.py` (the working folder read-only, nothing else of
    the home readable, no network), no user configuration or rules, and the separate Codex home made for arm C, which
    has no global instructions; the sessions of arm C's Codex steps are in that home and are not readable under the
    profile. The profile was tried first without a model, with `codex sandbox`, on this version of Codex: the five
    files are readable; the project folder, the truth, the arms, both Codex homes, `~/.claude`, a write in the working
    folder and the network are all refused. The rollout shows what Astra was given: Codex's own instructions, the
    description of the sandbox, the environment block (folder, shell, date) and the prompt.
  - Fable: `claude -p` launched as the arms' `./analyst` is (no user settings, no MCP server, the global `CLAUDE.md`
    excluded), with only the tools Read, Glob and Grep, and reads outside the working folder denied. Tried first with
    two `claude-haiku-5-5` probes: the model reports no instruction or memory file, a read of the project's memory
    and of the global `CLAUDE.md` is refused, a read in the working folder works; the probe's transcript and the
    reviewer's do not contain the global `CLAUDE.md`.
- **What each read**, from Codex's rollout and from Claude Code's transcript, not from the reviewers' own word:
  - Astra ran {len(calls)} commands, all `cat` on the five files. The first, on all five at once, came back truncated;
    the next three read `report/analysis.md`, `report/error_analysis.md` and the other three files again, not
    truncated. Commands and size of each output are listed below.
  - Fable made {len(tools)} tool calls, one Read per file, none refused.
- **Limits.**
  - The control session, which wrote three of the four documents, wrote the prompt (before the scores), copied the
    rubric and launched both reviewers. Neither reviewer saw anything else of it.
  - Fable is of the same family as the author of three documents (Claude); Astra is of the same lab as the author of
    the Reflection (Codex, `gpt-6.1-terra`), and was told nothing about who wrote what beyond what the documents say.
  - Claude Code gives every session the account's e-mail address as context; the Fable reviewer received it. Nothing
    else about the user or the project reached it.
  - The reviewers judged five files. What they could not judge is at the end of each review.
- **What is done with the gaps:** `logs/control_checks/2026-11-30-final-blind-review-decisions.md`.
- **Source of this file:** the launcher's outputs in a folder outside the repository; Codex's rollout (sha256
  `{sha(rollouts[0])[:16]}…`) and Claude Code's transcript (sha256 `{sha(tr)[:16]}…`), which are not in the
  repository. Prompt and reviews are copied unchanged by `tools/make_record_final_review.py`.

## The five files

| File | sha256 |
|---|---|
{files}

## The two commands

{fence}text
{' '.join(man['astra']['command'])}

{' '.join(man['fable']['command'])}
{fence}

## What Astra ran

{fence}text
{chr(10).join(f'{c}{chr(10)}    -> output of {n} characters' + (', truncated' if t else '') for c, (n, t) in zip(calls, outs))}
{fence}

## What Fable read

{fence}text
{chr(10).join(tools)}
{fence}

## Prompt (the same for both)

{fence}text
{prompt}
{fence}

## Astra's review

{fence}text
{astra}
{fence}

## Fable's review

{fence}text
{fable}
{fence}
""")
print(f"written {out}: Astra {len(astra.split())} words, {len(calls)} commands; Fable {len(fable.split())} words, {len(tools)} tool calls")

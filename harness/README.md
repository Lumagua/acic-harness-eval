# Harness

`my-analysis/` is the analyst's project template at commit `b0cac671730bc1a40766d2c3a944217bb3162910`
of its own repository. The skills are the copies the harness arms ran, taken from the arms at their freeze
tags. One change was made to the template (5/12/2026, at Ludovico's request): in line 4 of
`my-analysis/README.md` the name of the course's instructor is replaced by "the course instructor"; every
other file is as committed.

Three files were not copied into the arms: the skills read them live from the user's `~/.claude`
(`reference/wf-modes.md`, `reference/ricevuta.py`, and the skill `check-data`). When the skills were copied
into the first harness arm, on 17/11/2026 at 15:56, the first 12 hex digits of their sha256 were written in
that commit's message (`a8a7ae1` of `B-try1`, in the original history). The copies here have those hashes:
`wf-modes.md` is the version committed in `~/.claude` on 11/11, `check-data` has not changed since, and
`ricevuta.py` had an uncommitted change on 17/11 and was recovered from the backup Claude Code took on
23/11 at 11:33, just before the file was next edited. So the same bytes were on the Mac before the first
harness run and after the last one (B, C and C-all ran from 17/11 to 22/11). Not shown: that no file was
changed and changed back in between.

`reference/ricevuta.py`, the receipt tool, has its documentation and its messages in Italian: it is here
as the skills ran it, and the receipts in `logs/verifiche` carry its Italian field names.
This file is written by `provenance/build_repo.py`.

| File | Source | Same in every arm that holds it | Equal to the file on the Mac at build time | sha256 |
|---|---|---|---|---|
| `skills/grill-me/SKILL.md` | the copy inside arm B, C, C-all | yes | yes | `acb7a1251f2c06ea9d3b3073eefafca487b11ec4a52f2dcfa275f3b3ea375911` |
| `skills/create-spec/SKILL.md` | the copy inside arm B, C, C-all | yes | **no** | `c2fd8285e4b929c3becd8519e5956ae4984f3bfddb0b13a122875ff119f1edb3` |
| `skills/wf-build/SKILL.md` | the copy inside arm B, C, C-all | yes | **no** | `f02c233fb9bd428c7e1b5ac93b0031632df1e9080f7c1ae2173d99f33142908e` |
| `skills/wf-audit/SKILL.md` | the copy inside arm B, C, C-all | yes | **no** | `93b14b6bc4bfd7156587bd2fee4f5652e97cf1dfe32a38eaedd09704ecd4068e` |
| `skills/check-data/SKILL.md` | ~/.claude/skills (no arm holds a copy); its sha256 begins with `d2908be6a8e2`, the prefix recorded on 17/11 | — | yes | `d2908be6a8e22fb365ba47a00ff6eb01cd3f47c9fd77f7ba1c854d776c0165e5` |
| `reference/wf-modes.md` | the file as it was on the Mac when the arms ran (sha256 prefix `b451afe9b068`, recorded on 17/11) | — | **no** | `b451afe9b0682b2f5bc064290277d6e3fb801448e249fe509fe451af1e2118d5` |
| `reference/ricevuta.py` | the file as it was on the Mac when the arms ran (sha256 prefix `4edf6b56c8e1`, recorded on 17/11) | — | **no** | `4edf6b56c8e198226161d2f65cab25b0da60def16a80e57dad0212953ae3f7bc` |

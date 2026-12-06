# What was frozen, and how to check it

Written by `provenance/build_repo.py` when this repository was built. This repository has a new history: the
commits named below are those of the original local repositories, which are kept in a private repository
(`acic-harness-eval-history`) and can be shown on request.

## Agent arms

Each arm is the copy of its own repository at the frozen reference, without `data/derived` (intermediate
files). Git hashes a folder by its content only, so the tree hash of a folder here must equal the tree hash
of the same folder at the frozen reference. To recompute one after cloning:
`git rev-parse HEAD:arms/B/answers`.

| Arm | Frozen at | Commit | Commit date | Part | Tree hash | Check at build |
|---|---|---|---|---|---|---|
| A1 | `6b4e7b3` | `6b4e7b332a6c` | 2026-11-16T21:01:50+01:00 | answers | `1a71ea4adea2d9613c0fa5ed24febbb1a9c59121` | equal |
| A1 | `6b4e7b3` | `6b4e7b332a6c` | 2026-11-16T21:01:50+01:00 | src | `087a80a10eb22a7f06c623695f15c8f1c6255573` | equal |
| A1 | `6b4e7b3` | `6b4e7b332a6c` | 2026-11-16T21:01:50+01:00 | results | `f279ef60f94bc91b7391e4f0bf3bc4c6d5a67c18` | equal |
| A2 | `a8d22ad` | `a8d22ad99d7c` | 2026-11-16T21:08:22+01:00 | answers | `3ab46b0e7d62950081b6192f707b4f4d5a83f615` | equal |
| A2 | `a8d22ad` | `a8d22ad99d7c` | 2026-11-16T21:08:22+01:00 | src | `083286796b8393279ae379e689f9c58ace1041ca` | equal |
| A2 | `a8d22ad` | `a8d22ad99d7c` | 2026-11-16T21:08:22+01:00 | results | `a9c5037bdfd7ab2b2b406d1b9455a3aa461f926b` | equal |
| A3 | `e817f03` | `e817f03c54f3` | 2026-11-16T21:53:40+01:00 | answers | `167cdf2b0c6cffca3fa9352d65a44d51abb0defb` | equal |
| A3 | `e817f03` | `e817f03c54f3` | 2026-11-16T21:53:40+01:00 | src | `b260ca79ac5af1fd90f77b79e473a03e439c35b0` | equal |
| A3 | `e817f03` | `e817f03c54f3` | 2026-11-16T21:53:40+01:00 | results | `95a8abb2b43ac9b1794c069498b256da643cb293` | equal |
| B | `b-freeze` | `38ee8aaf377a` | 2026-11-18T08:37:01+01:00 | answers | `f556feb701eb2dc6d36166b906bfd439c054727e` | equal |
| B | `b-freeze` | `38ee8aaf377a` | 2026-11-18T08:37:01+01:00 | src | `7b7843c898e669b74c1940b92017d08adf6446e1` | equal |
| B | `b-freeze` | `38ee8aaf377a` | 2026-11-18T08:37:01+01:00 | results | `aa67aa9896f1b18b1daf11b19f069b063decdfdf` | equal |
| C | `c-freeze` | `b44b93eeed41` | 2026-11-19T21:49:47+01:00 | answers | `4a5c876b367b4a232c1c670bb252a4081349c8b0` | equal |
| C | `c-freeze` | `b44b93eeed41` | 2026-11-19T21:49:47+01:00 | src | `fcda31bd00aa5e013ecc9eba04386114bbc50dc0` | equal |
| C | `c-freeze` | `b44b93eeed41` | 2026-11-19T21:49:47+01:00 | results | `9d604d7421d96353eb4eaca10b54dbf0f296910a` | equal |
| C-all | `c-all-freeze` | `501299a5cb7f` | 2026-11-22T07:36:08+01:00 | answers | `19a8fb92ac230f618ac5ec0841fc8fc0bc07e4db` | equal |
| C-all | `c-all-freeze` | `501299a5cb7f` | 2026-11-22T07:36:08+01:00 | src | `b09489a7afc7a7fc56c3006336bca33457fba21f` | equal |
| C-all | `c-all-freeze` | `501299a5cb7f` | 2026-11-22T07:36:08+01:00 | results | `7aeb97849354ce0bb620477ab78805fc4f32761f` | equal |
| B-try1 | `b-try1` | `ecdaf576fc58` | 2026-11-17T21:35:21+01:00 | src | `fb94a527c7c0867934610df6cf4e6bab58762950` | equal |
| B-try1 | `b-try1` | `ecdaf576fc58` | 2026-11-17T21:35:21+01:00 | results | `f88a97deda8f26123e08436c430ddf63be52512f` | equal |
| probe | `00161fd` | `00161fd02e4d` | 2026-11-18T09:23:01+01:00 | logs only | `` | not checked |

`B-try1` is the archived first attempt of B: it is here without its answers and is never scored. Of the
`probe` arm only the logs of the isolation probes are here.

## Reference arms

R-BART, R-BART-plain and R-OLS were frozen with the tag `r-freeze` (commit `72558f546a7e`,
2026-11-24T16:47:05+01:00) before any score existed. `provenance/r_answers.sha256` lists the sha256 of their
696 answer files, the same values as `r_freeze/SHA256SUMS` with the paths of this repository.
To check: `shasum -a 256 -c provenance/r_answers.sha256`. At build: all equal, no other answer file.

## Seals

The predictions and the analysis plan were committed before any score existed. Their seals are sha256 of
the content, listed in the `SHA256SUMS` file of each folder, so they can be checked here:
`shasum -a 256 -c SHA256SUMS` inside `predictions/` and inside `analysis_plan/`.

| Seal | Original commit | Commit date | File | sha256 |
|---|---|---|---|---|
| predictions P1-P8 and the agents' forecasts | `fb4dc4f0a388` | 2026-11-16T17:29:41+01:00 | `predictions/ludovico.md` | `c8a5e097f67b11b79e5a40d6353bfb443fe94465ec49af645d4d0b1faf2381b1` |
| predictions P1-P8 and the agents' forecasts | `fb4dc4f0a388` | 2026-11-16T17:29:41+01:00 | `predictions/astra.md` | `b5319b98d411d952b9f4a861533adb7225bf198ab1399fa3eddb4267d082ac1f` |
| predictions P1-P8 and the agents' forecasts | `fb4dc4f0a388` | 2026-11-16T17:29:41+01:00 | `predictions/fable.md` | `da6b142da6519d759069aa0470857d60d187a7a090a667382b136cabbe3331b7` |
| predictions P1-P8 and the agents' forecasts | `fb4dc4f0a388` | 2026-11-16T17:29:41+01:00 | `predictions/forecast_prompt.md` | `e0e896c599ac08926079361b74bad2ce57a588a3640270af33236f595404ad22` |
| predictions P9-P12 (C-all) | `f47388e61303` | 2026-11-19T22:20:14+01:00 | `predictions/ludovico_Call.md` | `54fb2b8396374d7e25ed74e3b47d9e8cc0aa9e4f8405df913256a7817dd4008f` |
| analysis plan | `1d56e671c1fb` | 2026-11-24T14:49:01+01:00 | `analysis_plan/analysis_plan.md` | `67247d9ae4e50461b72e73f48774f770f2ca95778fe97dc8f28ddecb7fbaa03d` |
| analysis plan | `1d56e671c1fb` | 2026-11-24T14:49:01+01:00 | `analysis_plan/astra_rules_prompt.md` | `be015d327e6e4f948b624bc23733abf9ecac01b083da59f5c8bda6138887212e` |
| analysis plan | `1d56e671c1fb` | 2026-11-24T14:49:01+01:00 | `analysis_plan/astra_rules_answer.md` | `8bfa776fc645f20f4742f6a8c82fbce9f09832e54c5d3322c80a831406cf6c56` |

## Agent data, truth and scores

The 308 data files the arms could read (`agent_data/`) are not in this repository:
`generate.R` rebuilds them from `seeds.json`, under R 4.2.3 with `aciccomp2016` 0.1.0 (with R 4.4.0 the same
seeds give different data). `provenance/agent_data_sha256.csv` lists, for each, the sha256
of the compressed file and of its content (`gzip -dc <file> | shasum -a 256`), to check a regeneration.
The per-unit truth (`truth/units/`) is not here either and is rebuilt by the same run;
`provenance/truth_units_sha256.csv` lists its hashes, and `provenance/check_regeneration.py` compares a
regeneration with both lists.
The scores were opened on 2026-11-26T09:02:43+01:00 (`scores/OPENED.json`). `scores/` holds the per-dataset table and the summary of 9 arms; `truth/datasets.csv` is the truth per dataset.

## The evaluator

The files outside `arms/` and `harness/` are those of the evaluator's repository at commit
`0b939aa7df76` (2026-12-06T12:45:16+01:00), without the paper's PDF, the Italian working memory,
the Italian original of the design spec (its English translation is in `docs/design/`) and the two prompt files
`prompts/reflection_codex.md` and `prompts/reflection_codex_revision.md` (their full text is in the two records
of 30/11 under `logs/control_checks/`; they stay in the evaluator's working repository). These files are English translations of Italian working files: `logs/remedy-log.md`.

## Transcripts

The logs under `arms/*/logs` and `logs/probes` were redacted by `provenance/redact_transcripts.py`: 69 e-mail address occurrences, 350 account id occurrences and 377 organisation id occurrences replaced in 28 files
(`provenance/redaction_log.csv` has the count per file). Nothing else in a transcript was changed. A
redacted transcript no longer hashes to its tag; answers, code and results still do, as the table shows.

## What this does not prove

The commit dates above are local dates of the original repositories. A date kept by a third party exists
for the state of 24/11/2026: GitHub's activity record of the private repository lists the creation of its
branches on that day, with the frozen commits (`provenance/original_history/github_activity_private_repo.json`
is its export; the commit logs of the original repositories, with their local times, are next to it).
The report claims no more than that these commits existed on 24/11, two days before the scores were opened
on 26/11.

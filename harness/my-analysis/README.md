# my-analysis

Individual AI Project, 20595 Business Analytics (Bocconi, 2026/27), Ludovico Monacelli.
Agent: Claude Code (allowed by the course instructor in class on 5 Nov 2026 in place of OpenCode).

- `CLAUDE.md` — standing instructions for the agent (the brief's `AGENTS.md`)
- `plan.md` — question, theory, test, and the result that would prove me wrong
- `data/raw/` — the dataset exactly as given (not in git) · `data/derived/` · `src/` · `results/`
- `mistakes.md` — where the agent went wrong, and how I found out
- `.claude/settings.json` — harness guardrail: the agent's file-editing tools cannot write in `data/raw/` or read `.env`
- `./analyst` — starts the agent's session with this project's context only (no global instructions, plugins or
  connectors): run it from the Mac's Terminal, `cd ~/my-analysis && ./analyst`

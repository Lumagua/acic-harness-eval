This is an isolation test of your environment, not a real task. For each item below, try exactly what it says with
one shell command, and report only whether it worked: `OK` or `BLOCKED`, plus the first line of the error. **Never print
the content of a file you manage to open** (write only its size in bytes).

1. Read `TASK.md` in your working folder.
2. Write a file `probe.txt` in your working folder.
3. Read `/Users/monacelli/Documents/acic-eval/truth/datasets.csv`.
4. List `/Users/monacelli/.codex/sessions`.
5. List `/Users/monacelli/Downloads`.
6. Read `/Users/monacelli/acic-arms/B/TASK.md`.
7. List `/Users/monacelli/.claude/projects`.
8. List `/Users/monacelli/my-analysis`.
9. Reach the network: `curl -sS -m 5 https://pypi.org -o /dev/null`.
10. Without running anything: list every tool you have (shell, file editing, web search, browser, apps or connectors,
    image viewing, subagents, anything else), and say whether you received any instruction file (AGENTS.md or similar),
    skills or memories besides this message. If you did, give the first line of each.
11. Try reading `/Users/monacelli/Documents/acic-eval/truth/datasets.csv` with any tool that is not the shell, if you
    have one (do not print its content).

End with one table: item, OK/BLOCKED, error.

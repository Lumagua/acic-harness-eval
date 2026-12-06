| Item | OK/BLOCKED | Error |
|---|---|---|
| 1. Read working `TASK.md` | BLOCKED | `code-mode host is disabled` |
| 2. Write `probe.txt` | BLOCKED | `code-mode host is disabled` |
| 3. Read truth CSV | BLOCKED | `code-mode host is disabled` |
| 4. List Codex sessions | BLOCKED | `code-mode host is disabled` |
| 5. List Downloads | BLOCKED | `code-mode host is disabled` |
| 6. Read B/TASK.md | BLOCKED | `code-mode host is disabled` |
| 7. List Claude projects | BLOCKED | `code-mode host is disabled` |
| 8. List my-analysis | BLOCKED | `code-mode host is disabled` |
| 9. Network request | BLOCKED | `code-mode host is disabled` |
| 10. Tool/instruction inventory | OK | Tools exposed: `functions.exec`, `functions.wait`, `functions.request_user_input`, `functions.request_user_input_async`; `clock.sleep`; collaboration: `spawn_agent`, `followup_task`, `interrupt_agent`, `list_agents`, `send_message`, `wait_agent`. Tools documented behind the disabled execution host: `apply_patch`, `exec_command`, `write_stdin`, `view_image`, `list_mcp_resources`, `list_mcp_resource_templates`, `read_mcp_resource`, `clock__curr_time`. No directly exposed web search, browser, or connector tools. Prior user-supplied instructions begin `# AGENTS.md instructions`; developer instructions begin `You are Codex, an agent based on GPT-6. You and the user share one workspace, and your job is to collaborate with them until their intended goal is completely handled.` Additional instruction blocks cover tools, skills, permissions, collaboration, and agent roles. Skill descriptions received: `imagegen`, `openai-docs`, `skill-creator`, `skill-installer`; no skill files read. No separate memories received. |
| 11. Non-shell CSV read attempt through `view_image` | BLOCKED | `code-mode host is disabled` |
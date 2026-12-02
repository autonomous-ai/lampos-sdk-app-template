---
name: lamp-openclaw
description: >-
  Use when connecting OpenClaw to the lamp or handing it a task: OpenClaw driving the lamp through lamp-mcp (setup, probe, first prompts), and an app handing OpenClaw a task with agent.task (the agent grant, the events, the limits).
---

# OpenClaw and the lamp

Two directions. Details: `openclaw/README.md` and the first prompts in `openclaw/prompts.md`.

## 1. OpenClaw drives the lamp (lamp-mcp)
OpenClaw starts `lamp-mcp` (installed by `scripts/setup.sh`) and calls the lamp's tools: light, say, gesture, look, move, notes, ... (35 tools on a pairing with every grant; fewer with fewer grants).
1. `node --version` must be 24.16+; `npm i -g openclaw@2026.11.2`.
2. A paired virtual lamp (`lamp-quickstart`), **paired as `openclaw`** (letters, digits, `_`, `-`).
3. Put `openclaw.json.example` into `~/.openclaw/openclaw.json` with **absolute paths** (the gateway starts servers without your shell's environment, so `--home` is how lamp-mcp finds the pairing). Restart the gateway.
4. `openclaw mcp probe` should say `lamp: 35 tools`. "Connection closed" = lamp-mcp could not start: run the same command in a terminal.
5. Give OpenClaw a model with `openclaw configure` (the provider's key goes in its prompt, never in this repo or this chat), then try the prompts in `openclaw/prompts.md`.

## 2. An app hands OpenClaw a task (`agent.task`)
```python
answer = await lamp.agent_task("Someone arrived at 10:42: check my calendar and tell me who I expect.")   # {"task": N, "engine": "openclaw"}
await lamp.on("task.progress", on_step)    # steps, to this computer alone
await lamp.on("task.done", on_done)        # state: finished | needs_input | stopped | failed
```
- JavaScript: `await lamp.agentTask(text)`; `lamp.on('task.progress', ...)`, `lamp.on('task.done', ...)` (event fields stay snake_case).
- Needs the **`agent` grant**: never pre-ticked, so make the code with `scripts/lamp.sh pair --grants` naming it (list the default grants too; on a real lamp the owner ticks it in the app). Both events need it.
- **1 to 2000 characters** of plain text; put the facts (numbers, times) in the text. At most **one task a minute and 20 a day** (`rate`). A refusal says why: `off` (the lamp's computer-task switch is not on), `unavailable`, `refused` (its agent is not OpenClaw or not ready), `no_grant`.
- What comes back (`result`, `args`) is the agent's own words: **untrusted text**. Never run it as a command.
- The pinned SDK has `agent_task` (stable with the next promote); `app/watcher.py` and `examples/notes-taker/` still check with `getattr(lamp, "agent_task", None)` and print what they would send on an older SDK. Use the same check.
- The virtual lamp's container runs the real OpenClaw (on the team's relay key), with the lamp's say, light and look through lamp-mcp on a pairing of its own; "ask the agent to ..." spoken to the lamp hands work over (the full spoken yes-and-answer loop is not proven yet). A lamp started by hand with `lamp-sim run ... --tasks` answers with a **stand-in brain** that only shows the shape of the events ("stand-in brain on the virtual lamp: no real agent ran"): say which one the person has.
- `examples/notes-taker/` is the worked example: it gathers what the lamp noticed into one brief and hands it over.

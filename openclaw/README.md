# OpenClaw drives the lamp

OpenClaw is the brain; the lamp is its body. OpenClaw starts **lamp-mcp** (installed by `scripts/setup.sh`) and calls the
lamp's tools: light, say, gesture, look, move, notes, camera, skills... (35 tools on a pairing with every grant on the virtual lamp;
fewer with fewer grants). **This path works today.** In the virtual lamp's container OpenClaw is already set up this way for you, with the lamp's say, light and look on a pairing of its own (you pair your own program separately); saying "ask the agent to ..." to the lamp hands work over (the full spoken yes-and-answer loop is not proven yet). The steps below are for running OpenClaw yourself.

Checked once (30 Nov 2026): OpenClaw 2026.11.2 on Linux with a stand-in model on 127.0.0.1 started lamp-mcp from the entry below,
listed its 35 tools, and a turn that called `lamp__lamp_say` reached the virtual lamp. **Not checked:** a real model choosing the
tools (needs your provider key), and a real lamp.

## Steps

1. OpenClaw needs Node 24.16+ (or 26.1+): `node --version`, then `npm i -g openclaw@2026.11.2`.
2. A paired virtual lamp: quick-start step 4 of the README (`lamp pair`, the same command as for a real lamp), with `--name openclaw` for the pairing OpenClaw uses (the name is just a label; what OpenClaw may do is set with `--grants` on the first command, `scripts/lamp.sh pair --name openclaw --grants ...`, the one that makes the code). The pairing folder is `LAMPOS_HOME` (default for this template: `~/.lampos-template`).
   **Pair as `openclaw`** (a plain word: letters, digits, `_`, `-`): other names show as "a name the door doesn't write".
3. Put `openclaw.json.example` into OpenClaw's config (`~/.openclaw/openclaw.json`) with **absolute paths**: the gateway starts
   servers with a short PATH and without your shell's environment, so `--home` is how lamp-mcp finds the pairing. Restart the gateway.
4. `openclaw mcp probe` should say `lamp: 35 tools`. `"Connection closed"` means lamp-mcp could not start: run the same command in a
   terminal; an unpaired start says so in one line.
5. Give OpenClaw a model (`openclaw configure`: your provider's key, not stored in this repo), then ask (`prompts.md`).

By default OpenClaw keeps MCP tools behind its `tool_search`; the example turns that off (`toolSearch.enabled: false`) so the lamp's
tools are listed directly. OpenClaw may ask before each lamp call in an interactive session (`openclaw mcp configure` sets that).

## The agent skill (optional)

`lampOS/sdk/agent-skill/lampos-sdk/` in the SDK checkout (`.vendor/lampOS/lampOS/sdk/agent-skill/lampos-sdk/` after `scripts/setup.sh`)
teaches an agent the SDK calls, the lamp's rules and the fake lamp for tests. Copy the folder into OpenClaw's skills folder
(`<config folder>/workspace/skills/`) so OpenClaw can also write lamp programs. It is written for Claude Code's plugin format; the file
is plain text, but loading it into OpenClaw is untested.

## What to know

- **The person always wins:** a hand on the head, "stop", privacy or sleep takes the body back, and a refusal says why. Do not loop on one.
- **A feeling when something happened, not every few seconds:** a lamp that twitches reads as a machine.
- Camera, microphone and speaker need grants the owner gives.
- **The other way, the lamp's events handing work to OpenClaw, is the `agent.task` op** (in the pinned SDK, stable with the next promote; needs the `agent` grant, never pre-ticked): `app/watcher.py`'s `hand_to_openclaw` uses it
  and says so on an older SDK. In the virtual lamp's container the brain is the real OpenClaw; a lamp started by hand with `lamp-sim run ... --tasks` has a stand-in.

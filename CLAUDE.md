# Lamp app template

An app template for a lampOS lamp: Python or JavaScript programs that talk to a **virtual lamp** (the real lamp software on this computer) or a real one. Start from the skills in `.claude/skills/`; read the one that fits before you act:

- `lamp-quickstart`: set up the virtual lamp, install the SDK, pair, run the first app
- `lamp-sdk-app`, `lamp-app-patterns`: write or change an app, ideas
- `lamp-openclaw`: OpenClaw (the lamp's brain) and `agent.task`
- `lamp-ship-app`: package the app and run it on a real lamp
- `lamp-troubleshoot`: when something breaks

Three rules:

1. **Keys: use them, never leak them.** The relay key lives in `.env` (gitignored): if the person gives you their key, put it there for them (`RELAY_KEY=...`) and run `scripts/lamp.sh`; it is stored for the lamp from there. Don't print it back, don't commit it, don't put it on a command line or in a log. The lamp's pairing code and pin are typed by the person (`scripts/pair-lamp.sh` asks at hidden prompts).
2. **Small, natural moves.** A lamp is a living thing, not a machine: nods, glances, soft light. Nothing exhaustive or repeated on its own (no scanning the room, no loops of motion) unless the person asks for it.
3. **Check before you ship.** Run the tests and the app on the virtual lamp first; ask the person before anything goes to a real lamp or the Store. Stop a program with Ctrl-C, never `pkill -f`.

`scripts/lamp.sh` is the one command that does the setup, the build, the key and the start. The steps are in `docs/setup.md`, the details in `docs/`.

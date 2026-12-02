# Lamp app template

An app template for a lampOS lamp: Python or JavaScript programs that talk to a **virtual lamp** (the real lamp software on this computer) or a real one. Start from the skills in `.claude/skills/`; read the one that fits before you act:

- `lamp-quickstart`: set up the virtual lamp, install the SDK, pair, run the first app
- `lamp-sdk-app`, `lamp-app-patterns`: write or change an app, ideas
- `lamp-openclaw`: OpenClaw (the lamp's brain) and `agent.task`
- `lamp-ship-app`: package the app and run it on a real lamp
- `lamp-troubleshoot`: when something breaks

Three rules:

1. **Keys only at hidden prompts.** The relay key and the lamp's pairing code and pin are typed by the person at a hidden prompt (`keys set relay`, `scripts/pair-lamp.sh`). Never ask for them in chat, never write them to a file, a log or a command line, never `cat` a key file.
2. **Small, natural moves.** A lamp is a living thing, not a machine: nods, glances, soft light. Nothing exhaustive or repeated on its own (no scanning the room, no loops of motion) unless the person asks for it.
3. **Check before you ship.** Run the tests and the app on the virtual lamp first; ask the person before anything goes to a real lamp or the Store. Stop a program with Ctrl-C, never `pkill -f`.

The steps are in `docs/setup.md`, the details in `docs/`.

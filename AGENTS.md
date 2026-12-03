# Lamp app template

An app template for a lampOS lamp: Python or JavaScript programs that talk to a **virtual lamp** (the real lamp software on this computer) or a real one. Start from the skills in `.claude/skills/`; read the one that fits before you act:

- `lamp-quickstart`: set up the virtual lamp, install the SDK, pair, run the first app
- `lamp-sdk-app`, `lamp-app-patterns`: write or change an app, ideas
- `lamp-openclaw`: OpenClaw (the lamp's brain) and `agent.task`
- `lamp-ship-app`: package the app and run it on a real lamp
- `lamp-troubleshoot`: when something breaks

Three rules:

1. **Keys: use them, never leak them.** The relay key lives in `.env` (gitignored): if the person gives you their key, put it there for them (`RELAY_KEY=...`) and run `scripts/lamp.sh`; it is stored for the lamp from there. Don't print it back, don't commit it, don't put it on a command line or in a log. A stored key is not a checked key: do not tell the person the lamp has a voice until a spoken line was heard (the page's Say button, or a spoken reply). Pairing is yours to run. On the virtual lamp: `scripts/lamp.sh pair --name <app> --grants <list>` prints a line, and you run it with `.venv/bin/lamp` in front (the code and pin never leave this machine). On a real lamp: the person gives you the code and pin (from the app's "add a computer" screen) and you run `.venv/bin/lamp pair CODE --pin PIN --host <lamp> --name <app>`; `scripts/pair-lamp.sh` asks for them at hidden prompts instead, if they prefer. **Grants are chosen where the code is made** (`--grants` on the virtual lamp's `pair`, the ticks in the app for a real lamp): `lamp pair` itself has no `--grants`.
2. **Small, natural moves.** A lamp is a living thing, not a machine: nods, glances, soft light. Nothing exhaustive or repeated on its own (no scanning the room, no loops of motion) unless the person asks for it.
3. **Check before you ship.** Run the tests and the app on the virtual lamp first; ask the person before anything goes to a real lamp or the Store. Stop a program with Ctrl-C, never `pkill -f`. When you start an app, start it with `timeout 120` for a test, or in the background with its pid printed and the stop line said to the person (`kill <pid>`); stop what you started before you end your turn.

`scripts/lamp.sh` is the one command that does the setup, the build, the key and the start. The steps are in `docs/setup.md`, the details in `docs/`.

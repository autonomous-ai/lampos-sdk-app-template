# Lamp app template

Build an app for a lampOS lamp with the SDK (Python or JavaScript) against a **virtual lamp**: the real lamp software on your computer, OpenClaw (the lamp's brain) included ([what runs today](docs/what-runs-today.md)).

## With your agent

1. **Clone** the template and open the folder in Claude Code, Codex or Cursor (they read `CLAUDE.md`, `AGENTS.md` and the skills in `.claude/skills`):

   ```sh
   git lfs install && git clone https://github.com/autonomous-ai/lampos-sdk-app-template.git lamp-app-template && cd lamp-app-template
   ```

2. **Put your key in `.env`** (or tell your agent to): `cp .env.example .env`, then type the key after `RELAY_KEY=`. No key? Skip this: the lamp moves and lights up, without a voice.

3. **Start the lamp: `scripts/lamp.sh`**, or paste `Set up the virtual lamp, pair my app and run the first app. Follow the lamp-quickstart skill.` Your agent will ask you to run `scripts/lamp.sh` in your own terminal and leave it open (it runs until Ctrl-C); tell it when the page link shows, and it pairs and runs the first app (the code and pin never leave your computer). One command does what is missing (SDK, lamp code, the build: about 25 minutes the first time), stores the key from `.env`, starts the lamp and prints the page link and the pairing line. Edit the key later, run it again. Ports and the lamp's name go in `.env` too (`.env.example`).

Then, one at a time:

- `Build me a lamp app that <what you want it to do>. Follow lamp-app-patterns and lamp-sdk-app, and test it on the virtual lamp.`
- `Ship the app in this folder to my lamp (if none is mine yet, ask me which example). Follow lamp-ship-app, check it first, and ask me before you push it.`

## By hand

Needs git, git-lfs, Python 3.10+ with venv, Docker (Node 20+ for the JavaScript SDK). Fresh Mac: [setup, step by step](docs/setup.md#needs). In short:

```sh
git lfs install && git clone https://github.com/autonomous-ai/lampos-sdk-app-template.git lamp-app-template && cd lamp-app-template
git clone --depth 1 --branch "$(cat SDK_TAG)" https://github.com/autonomous-ai/lampOS.git .vendor/lampOS && git -C .vendor/lampOS lfs pull
./scripts/setup.sh                                  # the SDK, into .venv/
```

Then build, key, start and pair the lamp: [docs/setup.md](docs/setup.md) (the build takes about 25 minutes the first time).

## Your first app

`app/watcher.py` (about 50 lines) waits for a person to arrive, nods, and hands OpenClaw a task. Run it, then make someone walk in; change it to make it yours. Stop with Ctrl-C, never `pkill -f`.

```sh
.venv/bin/python -u app/watcher.py
scripts/lamp.sh sim people 1                        # someone walks in
```

## Next

- [OpenClaw drives the lamp](openclaw/README.md), [the notes-taker example](examples/notes-taker/README.md), [a public app to learn from: lamp-learn](examples/README.md#lamp-learn-language-lessons-a-public-app) (Python 3.11 or newer)
- Two ways to run on a real lamp, both fine: keep the app on your computer and drive a paired lamp ([docs/real-lamp.md](docs/real-lamp.md)), or ship it onto the lamp ([docs/ship-an-app.md](docs/ship-an-app.md)) so it runs when your computer is off.
- [The virtual lamp](docs/virtual-lamp.md), [pairing](docs/pairing.md), [the relay key](docs/relay-key.md), [your own thinking](docs/think.md), [other apps and tests](docs/more-apps-and-tests.md), [FAQ](docs/faq.md)

Apache License 2.0 (`LICENSE`, `NOTICE`).

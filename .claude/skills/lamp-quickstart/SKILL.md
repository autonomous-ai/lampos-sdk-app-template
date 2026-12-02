---
name: lamp-quickstart
description: >-
  Use when the person wants to get started with this template: set up the virtual lamp, install the SDK, pair, and run the first app. Also when they say "set up", "start the lamp", "first run" or ask how to begin.
---

# Lamp quick start

The virtual lamp is the real lamp software on this computer with a simulated body. The steps are in the template's `docs/setup.md` (read it for more). Needs git **and git-lfs** ("git: 'lfs' is not a git command" means it is missing), Python 3.10+ with venv (Ubuntu: `sudo apt install python3-venv`; a fresh Mac has only 3.9 and no git-lfs or Node: `brew install git-lfs python@3.12 node`, and `setup.sh` finds `python3.12` itself), Node 20+ only for the JavaScript SDK (`setup.sh` skips it with a note), Docker; run them top to bottom and tell the person what each step is doing.

1. **The voice key (optional).** If the person gives you their relay key, write it into `.env` for them (`cp .env.example .env` if there is none, then `RELAY_KEY=<key>`; `.env` is gitignored). Don't print it back, commit it or put it on a command line. No key: the lamp moves and lights up, without a voice. A key edited later takes effect at the next start of `scripts/lamp.sh`.
2. **Start the virtual lamp: `scripts/lamp.sh`** (template's folder). One command does what is missing: the SDK and the lamp's code (`setup.sh`: `.venv/`, `.vendor/lampOS`, `git lfs`), the image build (20 to 25 minutes the first time, it picks its compile jobs from Docker's memory itself; `LAMPOS_VIRTUAL_IMAGE=<tag>` reuses an image already built), the key from `.env` (or a `RELAY_KEY` in the environment), then the start. It prints the page address (`http://localhost:PORT/`) and one line starting `lamp pair`, and runs until Ctrl-C: **tell the person to run it in their own terminal** (and not to paste a next line while it asks anything). Ports, the lamp's name and its folder come from `.env` too (`.env.example`). Needs Docker running.
3. **Only if `scripts/lamp.sh` stopped on something:** the message says what; `docs/setup.md` has the same steps one by one, and `./scripts/update.sh` follows a moved lampOS branch.
4. **Pair yourself** (the lamp is running in the person's terminal; the code and pin stay on this machine). `scripts/lamp.sh pair --name my-app --grants body,light,speak,look,hear,sound,air,notes,agent` prints a fresh line (a code lives 5 minutes). **The grants go on this command, which makes the code; `lamp pair` has no `--grants`.** The `agent` grant lets `app/watcher.py` and the notes-taker hand OpenClaw a task (without it they print what they would ask). Run the printed line with `.venv/bin/` in front, then `hello`:
   ```sh
   export LAMPOS_HOME=$HOME/.lampos-template
   .venv/bin/lamp pair CODE --pin PIN --host 127.0.0.1 --port 7731 --name my-app    # the printed line
   .venv/bin/lamp hello        # lists what this computer may do (its grants)
   ```
   The default pairing has no camera, microphone, speaker or `agent` grant; ask for them on the first command: `scripts/lamp.sh pair --name my-app --grants body,light,look,camera`, then run the new line. Pairing again on the same `LAMPOS_HOME` replaces the pairing.
4b. **A real lamp instead:** `docs/real-lamp.md`. the person gives you the code and pin from the app's "add a computer" screen (the grants are what they ticked there) and you run `LAMPOS_HOME=$HOME/.lampos-real .venv/bin/lamp pair CODE --pin PIN --host lamp-xxxx.local --name my-app` (a `LAMPOS_HOME` of its own for this lamp; `scripts/pair-lamp.sh lamp-xxxx.local` asks for them at hidden prompts instead, if they prefer; don't write them to a file); `scripts/check-lamp.sh` says which lamp and what each app can do. The apps are the same.
5. **First app:** `.venv/bin/python -u app/watcher.py`. When a person arrives in the room the lamp nods. In the container nobody walks in by itself: `scripts/lamp.sh sim people 1` (also `sim air co2_ppm=1500`; `sim hear "good night lamp"` reaches only the apps' hear event, not the voice or OpenClaw: to talk to the lamp use the page's microphone), or use the page's microphone or buttons. Never type the lamp's folder for the container: `sim` finds it. On a by-hand lamp (no container): `lamp-sim people 0 "$LAMP_DIR"`, wait 6 s, `lamp-sim people 1 "$LAMP_DIR"`. Without the `agent` grant the watcher prints `would ask OpenClaw: ...` and says to pair with `--grants ...,agent`.

Then: `lamp-sdk-app` (change the app), `lamp-app-patterns` (ideas), `lamp-openclaw` (the brain), `lamp-troubleshoot` (when something breaks).

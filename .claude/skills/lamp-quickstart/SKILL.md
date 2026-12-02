---
name: lamp-quickstart
description: >-
  Use when the person wants to get started with this template: set up the virtual lamp, install the SDK, pair, and run the first app. Also when they say "set up", "start the lamp", "first run" or ask how to begin.
---

# Lamp quick start

The virtual lamp is the real lamp software on this computer with a simulated body. The steps are in the template's `docs/setup.md` (read it for more). Needs git **and git-lfs** ("git: 'lfs' is not a git command" means it is missing), Python 3.10+ with venv (Ubuntu: `sudo apt install python3-venv`; a fresh Mac has only 3.9 and no git-lfs or Node: `brew install git-lfs python@3.12 node`, and `setup.sh` finds `python3.12` itself), Node 20+ only for the JavaScript SDK (`setup.sh` skips it with a note), Docker; run them top to bottom and tell the person what each step is doing. **Never ask the person to paste a pairing code, pin or key into the chat.**

1. **Get the lamp's code** (in the template's folder):
   ```sh
   git lfs install                               # once per computer: without it the 3D model stays a 133-byte pointer file
   git clone --depth 1 --branch "$(cat SDK_TAG)" https://github.com/autonomous-ai/lampOS.git .vendor/lampOS
   cd .vendor/lampOS/lampOS && git lfs pull      # the lamp's 3D model is an LFS file
   ```
2. **The voice key:** the person puts it in `.env` (`RELAY_KEY=`); step 4's `./scripts/setup.sh` copies it into the key store and leaves `.env` as it is (re-running is quiet while the key is unchanged). Never read `.env`, never ask for the key in chat. **Build the virtual lamp and set the voice key** in `.vendor/lampOS/lampOS` (where step 1 left you; a new terminal must `cd` there first: the template's own folder has no `tools/`) with Docker Desktop on a Mac or Docker on Linux. The first build takes 20 to 25 minutes (it picks its compile jobs from Docker's memory itself). Run this line **on its own** and tell the person to use their own terminal: after the build it asks for the team's relay key at a hidden prompt, and a pasted next line would be taken as the key. Never put a key in a file, a command line or this chat.
   ```sh
   tools/virtual-lamp-docker.sh --build keys set relay
   ```
   Without a key the lamp still moves and lights up (it has no voice): build and start in one go with `tools/virtual-lamp-docker.sh --build --body mujoco`. `--build` tags the image `lampos-virtual:local`; `LAMPOS_VIRTUAL_IMAGE=<tag>` names the image to build or run instead (set it for both lines).
3. **Start the virtual lamp** (later starts take seconds; it runs until Ctrl-C, so the person's own terminal again):
   ```sh
   tools/virtual-lamp-docker.sh --body mujoco
   ```
   It prints the page address (`http://localhost:PORT/`, no key) and one line starting `lamp pair`. A key set while it runs is read at its next start.
4. **Install the SDK** (template's folder): `./scripts/setup.sh` (Python SDK and `lamp-mcp` into `.venv/`, the JavaScript SDK into `examples/lamp-only/js`). After the lampOS branch moves: `./scripts/update.sh`.
5. **Pair.** Same command as for a real lamp. The person runs the printed line themselves with `.venv/bin/` in front (a code lives 5 minutes; `tools/virtual-lamp-docker.sh pair --name my-app --grants body,light,speak,look,hear,sound,air,notes,agent` prints a new one, in `.vendor/lampOS/lampOS`; the `agent` grant lets `app/watcher.py` and the notes-taker hand OpenClaw a task, and without it they print what they would ask):
   ```sh
   export LAMPOS_HOME=$HOME/.lampos-template
   .venv/bin/lamp pair CODE --pin PIN --host 127.0.0.1 --port 7731 --name my-app    # the printed line
   .venv/bin/lamp hello        # lists what this computer may do (its grants)
   ```
   The default pairing has no camera, microphone, speaker or `agent` grant; ask with `--grants body,light,look,camera` when needed.
5b. **A real lamp instead:** `docs/real-lamp.md`. `scripts/pair-lamp.sh lamp-xxxx.local` asks for the code and pin at hidden prompts (never paste them in chat or a file) into a `LAMPOS_HOME` of its own; `scripts/check-lamp.sh` says which lamp and what each app can do. The apps are the same.
6. **First app:** `.venv/bin/python -u app/watcher.py`. When a person arrives in the room the lamp nods. In the container nobody walks in by itself: `tools/virtual-lamp-docker.sh sim people 1` in `.vendor/lampOS/lampOS` (also `sim air co2_ppm=1500`, `sim hear "good night lamp"`), or use the page's microphone or buttons. Never type the lamp's folder for the container: `sim` finds it. On a by-hand lamp (no container): `lamp-sim people 0 "$LAMP_DIR"`, wait 6 s, `lamp-sim people 1 "$LAMP_DIR"`. Without the `agent` grant the watcher prints `would ask OpenClaw: ...` and says to pair with `--grants ...,agent`.

Then: `lamp-sdk-app` (change the app), `lamp-app-patterns` (ideas), `lamp-openclaw` (the brain), `lamp-troubleshoot` (when something breaks).

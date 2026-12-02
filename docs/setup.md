# Set up by hand

**The short way: `scripts/lamp.sh`** does steps 1 to 3 below for you (SDK, lamp code, the build, the key from `.env`, the start) and prints the page link and the pairing line (step 4 pairs). The steps one by one, if you want them or it stopped: (the `lamp-quickstart` skill has the same). Paths are in the template's folder unless a step says otherwise.

<a id="needs"></a>**Needs:** git and git-lfs, Python 3.10+ with venv (Ubuntu: `sudo apt install python3-venv`), Docker, and Node 20+ if you want the JavaScript SDK.

**A fresh Mac** has git (it asks to install the Command Line Tools the first time), but Python 3.9 and no git-lfs or Node. With [Homebrew](https://brew.sh), and Docker Desktop for step 2:

```sh
brew install git-lfs python@3.12 node
```

`python@3.12` leaves `python3` at 3.9; `setup.sh` finds `python3.12` itself.

## Quick start

**1. Get the code.**

```sh
git lfs install        # once per computer: without it the 3D model stays a tiny pointer file
git clone https://github.com/autonomous-ai/lampos-sdk-app-template.git lamp-app-template && cd lamp-app-template
git clone --depth 1 --branch "$(cat SDK_TAG)" https://github.com/autonomous-ai/lampOS.git .vendor/lampOS
git -C .vendor/lampOS lfs pull
```

**2. Build the lamp, give it the team's [relay key](relay-key.md), start it.** In the template's folder, one line at a time (the key prompt would take a pasted next line as the key). `scripts/lamp.sh` is the lampOS launcher run from here: with a `.env` it also stores the `RELAY_KEY=` line quietly at every start (an unchanged key does nothing, a changed one is stored again) and passes the launcher's own `LAMPOS_*` settings from it (see `.env.example`).

```sh
scripts/lamp.sh --build keys set relay    # builds (about 25 minutes the first time), then asks for the key, hidden (or put it in .env: see below)
```

```sh
scripts/lamp.sh --body mujoco    # starts the lamp: prints a page address and a `lamp pair` line; Ctrl-C stops it
```

No key? The lamp still moves and lights up: build and start with `scripts/lamp.sh --build --body mujoco` instead.

**3. Install the SDK.** In a new terminal, in the template's folder.

```sh
./scripts/setup.sh
```

**4. Pair.** Same command as for a real lamp:

```sh
scripts/lamp.sh pair --name my-app --grants body,light,speak,look,hear,sound,air,notes,agent
```

Then run the line it prints in the template's folder, with `.venv/bin/` in front (an agent can do both steps):

```sh
export LAMPOS_HOME=$HOME/.lampos-template
.venv/bin/lamp pair CODE --pin PIN --host 127.0.0.1 --port 7731 --name my-app     # your printed line
```

`--name` is just a label for your program (on either command); `--grants` goes on the FIRST command, the one that makes the code (`lamp pair` itself has no `--grants`), and lists what it may do (move, light, speak, look, hear, notes...; `agent` = hand a job to OpenClaw). This list covers every app here; add `camera` for an app that reads the lamp's camera. Pair again on the same `LAMPOS_HOME` to change it.

**The relay key and settings from `.env`:** `scripts/lamp.sh` calls `./scripts/key-from-env.sh` at every start: it reads the `RELAY_KEY=` line of `.env` (or a `RELAY_KEY` in your environment) and stores it in `~/.lampos-virtual/keys` through the lamp's own `keys set relay --stdin`, so editing the key in `.env` takes effect at the next start. An unchanged key does nothing; `.env` is only read, never changed. The same `lamp.sh` passes `LAMPOS_DOOR_PORT`, `LAMPOS_PAGE_PORT`, `LAMPOS_VIRTUAL_NAME`, `LAMPOS_VIRTUAL_HOME` and `LAMPOS_VIRTUAL_IMAGE` from `.env` to the launcher (only these; commented in `.env.example`; a name already set in your shell wins; the key is never passed on). `.env` is gitignored.

Then run [your first app](../README.md#your-first-app).

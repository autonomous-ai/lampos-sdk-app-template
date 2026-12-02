# Set up by hand

The steps the agent prompts follow, one by one (the `lamp-quickstart` skill has the same). Paths are in the template's folder unless a step says otherwise.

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

**2. Build the lamp, give it the team's [relay key](docs/relay-key.md), start it.** In `.vendor/lampOS/lampOS`, one line at a time (the key prompt would take a pasted next line as the key).

```sh
cd .vendor/lampOS/lampOS && tools/virtual-lamp-docker.sh --build keys set relay    # builds (about 25 minutes the first time), then asks for the key, hidden
```

```sh
tools/virtual-lamp-docker.sh --body mujoco    # starts the lamp: prints a page address and a `lamp pair` line; Ctrl-C stops it
```

No key? The lamp still moves and lights up: build and start with `tools/virtual-lamp-docker.sh --build --body mujoco` instead.

**3. Install the SDK.** In a new terminal, in the template's folder.

```sh
./scripts/setup.sh
```

**4. Pair.** Same command as for a real lamp. In `.vendor/lampOS/lampOS`:

```sh
tools/virtual-lamp-docker.sh pair --name my-app --grants body,light,speak,look,hear,sound,air,notes,agent
```

Then paste the line it prints in the template's folder, with `.venv/bin/` in front:

```sh
export LAMPOS_HOME=$HOME/.lampos-template
.venv/bin/lamp pair CODE --pin PIN --host 127.0.0.1 --port 7731 --name my-app     # your printed line
```

`--name` is just a label for your program; `--grants` lists what it may do (move, light, speak, look, hear, notes...; `agent` = hand a job to OpenClaw). This list covers every app here; add `camera` for an app that reads the lamp's camera. Pair again on the same `LAMPOS_HOME` to change it.

**The relay key from `.env`:** `./scripts/setup.sh` (or `./scripts/key-from-env.sh`) reads the `RELAY_KEY=` line of `.env`, stores it in `~/.lampos-virtual/keys` through the lamp's own `keys set relay --stdin`, and leaves `.env` untouched (it may hold other things). Run again, it stays quiet while the key is unchanged and stores the new one when you change it. Agents are told never to read `.env` (`CLAUDE.md`, `.claude/settings.json`).

Then run [your first app](../README.md#your-first-app).

# Lamp app template: build an app for the lamp, with OpenClaw as its brain

A lampOS lamp is a small robot desk lamp: a head that turns, a ring of 32 lights, a voice. You write programs for it with the lampOS SDK
(Python or JavaScript). For now you build against the **virtual lamp**: the real lamp's software, running on your computer. Four steps, top to bottom.

## 1. Start the MuJoCo virtual lamp

The virtual lamp's body is a physics simulation (MuJoCo): the real lamp software runs on it, the lamp stands in a small room, and a person walks in.
`SDK_TAG` names the lampOS branch this template is tested against (`sim-2/mujoco-try`, an integration branch with the MuJoCo lamp, until it is in a stable tag).

```sh
git clone https://github.com/danieltran-hub/lampos-sdk-app-template.git lamp-app-template && cd lamp-app-template
git clone --depth 1 --branch "$(cat SDK_TAG)" https://github.com/autonomous-ai/lampOS.git .vendor/lampOS    # lampOS at SDK_TAG
cd .vendor/lampOS/lampOS && git lfs pull                                                                  # the lamp's 3D model is an LFS file
```

**Mac (and Linux), in a container: Docker Desktop is the only extra.**

```sh
tools/virtual-lamp-docker.sh --build --body mujoco      # builds the image (20 to 25 minutes the first time), starts the lamp, prints ONE page address
```

`--build` may stand anywhere among the arguments. Leave it running: Ctrl-C stops it. The lamp's door is on `127.0.0.1:7731` and the pairing for programs on your computer is written to
`~/.lampos-virtual`: **step 4 uses it** (`export LAMPOS_HOME=~/.lampos-virtual/sdk`), so you skip the pairing script there. Ports taken? `LAMPOS_DOOR_PORT=N LAMPOS_PAGE_PORT=N`.

**If the build stops with `could not compile lamp-voice ... (signal: 9, SIGKILL)`**, Docker ran out of memory: it did with Docker Desktop at 6 GB and the build's 4 jobs.
Give Docker more memory (Settings, Resources), or build with 2 jobs and start that image (from `.vendor/lampOS`; this built and ran at 6 GB on macOS 26, Apple silicon):

```sh
docker build --build-arg JOBS=2 -f lampOS/tools/virtual-lamp/Dockerfile -t lampos-virtual:local .
(cd lampOS && LAMPOS_VIRTUAL_IMAGE=lampos-virtual:local tools/virtual-lamp-docker.sh --body mujoco)
```

**Linux, without a container** (Rust, Python 3.10+, Node 20+, EGL or OSMesa; about 7.5 GB; a cold build was 6 minutes on a free 20-core laptop):

```sh
cargo build -p lamp-sim -p lamp-body -p lamp-control -p lamp-skills                     # the lamp's parts
python3 -m venv tools/mujoco/.venv && tools/mujoco/.venv/bin/pip install -r tools/mujoco/requirements-build.txt   # the build file: it also has what turns the CAD into the model
(cd tools/mujoco/lamp && ../.venv/bin/python build_assets.py)                           # the lamp's model from the CAD, about 12 s, once
mkdir -m 700 -p ~/.lampsim
export LAMP_DIR=$HOME/.lampsim/template-$$ && mkdir -m 700 "$LAMP_DIR"      # the lamp's own folder: it must exist before the room starts
export PORT=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
MUJOCO_GL=egl tools/mujoco/.venv/bin/python tools/mujoco/world/mujoco_body.py --dir "$LAMP_DIR" --walk 30,40 &    # the room and the physics; a person walks in at 30 s
target/debug/lamp-sim run "$LAMP_DIR" --bin-dir target/debug --listen 127.0.0.1:$PORT --mujoco "$LAMP_DIR/world.sock" &    # the real lamp on it
```

Stop with `kill %1 %2` and delete `$LAMP_DIR`. In other terminals: `export LAMP_DIR=... PORT=...` (same values) and `export PATH="$PWD/.vendor/lampOS/lampOS/target/debug:$PATH"`.
(`tools/virtual-lamp.sh --body mujoco` is the one-command Linux twin of the container line, from the same branch; not run by me.)

**A Mac, without a container:** the Linux lines above run on a Mac too (checked on macOS 26, Apple silicon, at `sim-2/mujoco-try`: pairing, say, gesture, light, `look`, and the
watcher's greeting when the person walks in), with two changes: `MUJOCO_GL=cgl` in place of `egl`, and a Python that MuJoCo has a wheel for (`python3.12 -m venv tools/mujoco/.venv`
worked; the newest Python may have none yet). Add `--camera` to the `lamp-sim run` line for the head camera's pictures. `tools/virtual-lamp.sh` itself still refuses a Mac.

The physics is **not physics-true**: masses, friction and the camera mount are estimates, and the yaw, shoulder, elbow and roll directions are not measured on a real lamp.
Known problems: none open on the current heads (earlier heads restarted `lamp-body` on a cold start and refused some head turns; they do not reproduce now).

## 2. Set up a relay key (optional)

The relay key gives the virtual lamp a real voice. It stays on your machine, in a file only you can read.

```sh
tools/virtual-lamp-docker.sh keys set relay     # container: a hidden prompt, kept in ~/.lampos-virtual/keys; do this before starting the lamp
lamp-sim keys set relay                         # Linux by hand: the same prompt (lamp-sim is in .vendor/lampOS/lampOS/target/debug)
```

Type or paste the key at the hidden prompt; never put it in a command line, a file in this folder, or git. **Without a key** the lamp still works: it moves,
lights, and hears typed lines (`lamp-sim hear "good night lamp" "$LAMP_DIR"`); it just has no voice of its own. Everything in steps 3 and 4 works without a key.
(Not run by me in the container; the by-hand command was run with a dummy key earlier. A real voice also needs a microphone and runs on Linux only.)

## 3. Install the SDK

From the template's folder (the SDKs are not on PyPI or npm yet, so they install from the lampOS checkout of step 1):

```sh
./scripts/setup.sh      # Python SDK + lamp-mcp into .venv/, JavaScript SDK into examples/lamp-only/js/node_modules
```

Or by hand, the same thing:

```sh
python3 -m venv .venv && .venv/bin/pip install -e .vendor/lampOS/lampOS/sdk/python -e .vendor/lampOS/lampOS/sdk/mcp     # Python
(cd examples/lamp-only/js && npm install --install-links ../../../.vendor/lampOS/lampOS/sdk/js)                              # JavaScript
.venv/bin/lamp --help                                                                                                     # it installed
```

## 4. Pair and build your first app: react to the person walking in

```sh
# container (Mac): the pairing is already written:   export LAMPOS_HOME=$HOME/.lampos-virtual/sdk
# Linux by hand:  ./scripts/pair-virtual.sh "$LAMP_DIR" "$PORT"; export LAMPOS_HOME=$HOME/.lampos-template    # pairs as "openclaw", the code is never printed
.venv/bin/lamp hello                        # lists what this computer may do
.venv/bin/python -u app/watcher.py        # your first app: it waits; when the person walks into the room it nods a greeting
```

Wait for the person to walk in (a few seconds to 30 s after the lamp started; the by-hand start's `--walk 30,40` sets it): the lamp nods a greeting and the app prints what it would hand to OpenClaw.
Open `app/watcher.py` (about 50 lines) and change it: that is your first app. The smallest lamp programs (say, gesture, light, look; Python and JavaScript) are in `examples/lamp-only/`:
`.venv/bin/python examples/lamp-only/python/app.py --once`. A lamp may refuse any call (`no_grant`, `rate`, `busy`, `private`...): that is normal, the examples catch it.

**Then OpenClaw (step 4b):** OpenClaw is the lamp's brain. It drives the lamp through lamp-mcp (35 tools) while your app reacts to the room
(`app/watcher.py`). Setup: [openclaw/README.md](openclaw/README.md); first prompts: [openclaw/prompts.md](openclaw/prompts.md).

---

# More

## What runs today and what waits

| piece | what | works today? |
|---|---|---|
| `openclaw/` | OpenClaw drives the lamp through **lamp-mcp** (35 tools: light, say, gesture, look, move, notes...) | **yes** (wiring checked with a stand-in model; a real model needs your key) |
| `app/watcher.py` | an app that reacts to what happens in the room (a person arrives) with a quick move of its own, and hands thinking to OpenClaw | the reaction **yes** (run on a virtual lamp: `lamp-sim people 1` made the lamp nod its greeting and the app printed "[coming]"); handing a task to OpenClaw is **coming** (needs the lamp's `agent.task` op, not in the pinned SDK; the app says "[coming]") |
| `examples/lamp-only/` | the smallest lamp program, Python and JavaScript, no brain: connect, say, gesture, light, look, `person.facing`, refusals | **yes**, checked on the virtual lamp |
| `examples/notes-taker/` | **example 1:** gathers what the lamp noticed (arrivals, sounds, the air, what it said), packs one plain-text brief, and asks the lamp's brain to describe it and write it to the owner's notes (`agent.task`) | the brief **yes** (run on the MuJoCo lamp); the hand-over **needs lampOS #9130** (tested on its fake lamp) |
| `examples/02-coming/` | example 2: to be defined | placeholder |
| `tests/`, `examples/lamp-only/js/test/` | smoke tests against the fake lamp (fast, no hardware) | **yes** |

**Pinned to** the lampOS ref in `SDK_TAG` (today the integration branch `sim-2/mujoco-try`). The SDKs are not on PyPI or npm yet, so `scripts/setup.sh` clones that tag
into `.vendor/` and installs from it. Needs Python 3.10+, Node 20+ (OpenClaw itself: Node 24.16+), git.

## Start the lamp without the 3D page

`target/debug/lamp-sim run "$LAMP_DIR" --bin-dir target/debug --listen 127.0.0.1:$PORT &` (from `.vendor/lampOS/lampOS`, after the build of step 1; `$LAMP_DIR` under a private `~/.lampsim`, not `/tmp`).
Camera, microphone and NPU are off unless you start it with them. `kill` it and delete `$LAMP_DIR` to stop. The tag builds and runs this way (checked in a fresh folder on Linux, and on macOS 26, Apple silicon).

**On macOS:** it builds and runs, pairs, speaks, gestures, lights, turns its head (`look`) and sends `person.arrived`. (Head turns were refused with `no_lease` on a Mac before
lampOS named a caller there; that fix is in `lamp-voice` and in `sim-2/mujoco-try`.) The lamp speaks through the Mac's `say`: `lamp-sim run --real-voice` is refused on a Mac (lampOS #6811), with or without a relay key.
macOS has no `timeout`; use `perl -e 'alarm 20; exec @ARGV' CMD` in scripts. (Checked on the lamp started with `lamp-sim run`.)

## OpenClaw drives the lamp

Follow `openclaw/README.md` (install OpenClaw, put `openclaw.json.example` in its config, `openclaw mcp probe`, give it a model), then the prompts in
`openclaw/prompts.md`: the lamp's light, body and voice answer on the virtual lamp.

## Run the other apps

```sh
.venv/bin/python -u app/watcher.py                      # greets a person who arrives, once a minute at most
lamp-sim people 0 "$LAMP_DIR"; sleep 6; lamp-sim people 1 "$LAMP_DIR"    # make someone arrive: an arrival needs 5 s of nobody first
(cd examples/lamp-only/js && node app.mjs --once)       # the JavaScript twin
LAMPOS_HOME=$LAMPOS_HOME ./scripts/check-virtual.sh     # both lamp-only apps, once, on the virtual lamp
.venv/bin/pytest -q                                     # smoke tests on the fake lamp
```

## Footnote: the fake lamp, for unit tests

`lamp fake --everything` (give it its own `LAMPOS_HOME`) and `lampos.testing.FakeLamp` / `lampos/testing` in JavaScript are a lamp that
answers the protocol and records what it was asked. The smoke tests use them. It is not the lamp's software: no body, no light, no voice.

## A real lamp (short)

The owner turns developer access on in the lamp's app and gives you a code: `lamp pair CODE --pin PIN --host HOST --name openclaw`. The owner
chooses the grants; the person at the lamp always wins (a hand on the head, "stop", privacy or sleep takes the body back).

## What to fill in

`REQUIREMENTS.md`, `RULES.md` and `EXPECTATIONS.md` are stubs for the project's owner to fill in. Nothing in them is decided yet.

## Keeping secrets out

Pairing folders, keys, codes and model keys never go in git (`.gitignore` keeps the usual ones out). The pairing lives in `LAMPOS_HOME`, outside this folder.

## License

Apache License 2.0 (`LICENSE`, `NOTICE`). Copyright 2026 the lamp app template authors.

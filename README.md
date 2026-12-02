# Lamp app template: build an app for the lamp, with OpenClaw as its brain

A lampOS lamp is a small robot desk lamp: a head that turns, a ring of 32 lights, a voice. You write programs for it with the lampOS SDK
(Python or JavaScript). For now you build against the **virtual lamp**: the real lamp's software, running on your computer. Four steps, top to bottom.

## 1. Start the MuJoCo virtual lamp

The virtual lamp's body is a physics simulation (MuJoCo): the real lamp software runs on it, the lamp stands in a small room, and a person walks in.
`SDK_TAG` names the lampOS branch this template is tested against (`sim-2/mujoco-try`, an integration branch with the MuJoCo lamp, until it is in a stable tag).
**You need:** git **and git-lfs** (the lamp's 3D model is an LFS file: `git: 'lfs' is not a git command` means git-lfs is missing), Python 3.10+ **with venv** (Ubuntu or Debian: `sudo apt install python3-venv`; `setup.sh` stops with that line if it is missing), Node 20+ (only for the JavaScript SDK: `setup.sh` skips that step with a note when Node is missing), and for the container path Docker (Docker Desktop on a Mac). `./scripts/setup.sh` says all of this before it starts.

```sh
git clone https://github.com/autonomous-ai/lampos-sdk-app-template.git lamp-app-template && cd lamp-app-template
git clone --depth 1 --branch "$(cat SDK_TAG)" https://github.com/autonomous-ai/lampOS.git .vendor/lampOS    # lampOS at SDK_TAG
cd .vendor/lampOS/lampOS && git lfs pull                                                                  # the lamp's 3D model is an LFS file
```

**Mac (and Linux), in a container: Docker Desktop is the only extra.**

```sh
tools/virtual-lamp-docker.sh --build --body mujoco      # builds the image (20 to 25 minutes the first time), starts the lamp, prints the page address and a pairing line
```

**Run it in `.vendor/lampOS/lampOS`**, where step 1 left you (in a new terminal `cd` there first: the template's own folder has no `tools/`). `--build` may stand anywhere among the arguments. `--build` tags the image `lampos-virtual:local`; `LAMPOS_VIRTUAL_IMAGE=<tag>` names the image to build or run instead. It compiles with as many jobs as the memory Docker has allows (one per 3 GB: two on Docker Desktop's default 6 GB), so nothing needs setting; `LAMPOS_BUILD_JOBS=N` only overrides it. Leave it running: Ctrl-C stops it and removes the container. It prints the page address, `http://localhost:PORT/` (no key: the page answers only to this computer, and only to its own address; open it there), then the
pairing line of **step 4**, the same command a real lamp takes. Ports taken? `LAMPOS_DOOR_PORT=N LAMPOS_PAGE_PORT=N`.

**The page** is a few plain buttons (no STOP: that stays on a real lamp). Its corner has "add a computer", which prints a new pairing line. The page is also the lamp's microphone and speaker (the browser asks for the microphone once; the real voice needs the relay key of step 2), and the room's camera wall is the browser's camera, only when you click "camera wall" and the browser allows it: the picture is drawn on the wall and kept nowhere. The container has no host camera or microphone of its own. The lamp's body is the real one with a real V1 lamp's reach, and its voice rides out hiccups as a real lamp's does.
**The camera:** the lamp's voice answers "look at this" from the lamp's own picture only when the lamp has its camera on (`tools/virtual-lamp.sh --camera`, or the host's camera for `lamp-sim --camera`); otherwise the eye is shut and the voice says so. A program of yours that wants the lamp's picture (`camera.snapshot`) is paired with the `camera` grant: `--grants body,light,look,camera` in step 4.

**Linux, without a container** (Rust, Python 3.10+, Node 20+, EGL or OSMesa; about 7.5 GB; a cold build was 6 minutes on a free 20-core laptop):

```sh
cargo build -p lamp-sim -p lamp-body -p lamp-control -p lamp-skills                     # the lamp's parts
python3 -m venv tools/mujoco/.venv && tools/mujoco/.venv/bin/pip install -r tools/mujoco/requirements-build.txt   # the build file: it also has what turns the CAD into the model
(cd tools/mujoco/lamp && ../.venv/bin/python build_assets.py)                           # the lamp's model from the CAD, about 12 s, once
mkdir -m 700 -p ~/.lampsim
export LAMP_DIR=$HOME/.lampsim/template-$$ && mkdir -m 700 "$LAMP_DIR"      # the lamp's own folder: it must exist before the room starts
export PORT=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
MUJOCO_GL=egl tools/mujoco/.venv/bin/python tools/mujoco/world/mujoco_body.py --dir "$LAMP_DIR" --stand-in --walk 30,40 &    # the room and the physics; with --stand-in a person walks in at 30 s (nobody does without it)
target/debug/lamp-sim run "$LAMP_DIR" --bin-dir target/debug --listen 127.0.0.1:$PORT --mujoco "$LAMP_DIR/world.sock" &    # the real lamp on it
```

Stop with `kill %1 %2` and delete `$LAMP_DIR`. In other terminals: `export LAMP_DIR=... PORT=...` (same values) and `export PATH="$PWD/.vendor/lampOS/lampOS/target/debug:$PATH"`.
(`tools/virtual-lamp.sh --body mujoco` is the one-command Linux twin of the container line, from the same branch; not run by me.)

The physics is **not physics-true**: masses, friction and the camera mount are estimates, and the yaw, shoulder, elbow and roll directions are not measured on a real lamp. The body's reach is a real V1 lamp's (lamp-75c9's servo spans and its reach map around the virtual lamp's home), so a far move is refused as it is on that lamp.
Known problems: none open on the current heads (earlier heads restarted `lamp-body` on a cold start and refused some head turns; they do not reproduce now).

**Already set up and the lampOS branch moved?** `./scripts/update.sh` fetches `SDK_TAG` into `.vendor/lampOS` again, pulls the 3D model (git-lfs) and reinstalls the JavaScript SDK (the setup clone is `--depth 1` and never updates by itself); then rebuild the lamp as above.

## 2. Set up a relay key (optional)

The relay key gives the virtual lamp a real voice. It stays on your machine, in a file only you can read.

```sh
tools/virtual-lamp-docker.sh keys set relay     # container, run in .vendor/lampOS/lampOS: a hidden prompt, kept in ~/.lampos-virtual/keys; do this before starting the lamp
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

The virtual lamp pairs **exactly like a real lamp**: `lamp pair CODE --pin PIN --host HOST --port PORT --name NAME`. The code is 8 digits and lives 5 minutes; the pin is 64 hex characters.
It is shown to you and nowhere else (not in a log, not in a file).

**Container (Mac, Linux):** the start printed the line. For a new one (name it `openclaw`):

```sh
tools/virtual-lamp-docker.sh pair --name openclaw     # run in .vendor/lampOS/lampOS; prints:  lamp pair 12345678 --pin <64 hex> --host 127.0.0.1 --port 7731 --name openclaw
```

(`tools/virtual-lamp.sh pair` is the same for the native launcher. The page's corner has an "add a computer" button that shows the same line.) Run the printed line where the SDK is, in this folder
(it is the `lamp` of step 3), into a pairing folder of its own:

```sh
export LAMPOS_HOME=$HOME/.lampos-template                  # this template's pairing folder (it is also what lamp-mcp and OpenClaw read)
.venv/bin/lamp pair 12345678 --pin <64 hex> --host 127.0.0.1 --port 7731 --name openclaw    # paste YOUR printed line, with .venv/bin/ in front
```

**Linux by hand (step 1's `lamp-sim run`):** there is no launcher, so ask the lamp for a code and give its two values to the same command:

```sh
.vendor/lampOS/lampOS/target/debug/lamp-sim code "$LAMP_DIR" --bin-dir .vendor/lampOS/lampOS/target/debug --grants body,light,speak,speech,look,hear,sound,air,device,notes,skills
# prints {"code":"12345678","pin":"<64 hex>"}; then:  .venv/bin/lamp pair CODE --pin PIN --host 127.0.0.1 --port "$PORT" --name openclaw
```

Then:

```sh
.venv/bin/lamp hello                        # lists what this computer may do
.venv/bin/python -u app/watcher.py        # your first app: it waits; when the person walks into the room it nods a greeting
```

The default grants are body, light, speak, speech, look, hear, sound, air, device, notes and skills: **no camera, microphone or speaker** (add `--grants a,b,...` to `pair` to ask for them) and **no `agent`**,
which the notes-taker example needs for `agent.task` (it is never pre-ticked: ask with `--grants`, listing the defaults too). A restarted virtual lamp has a new certificate and pin: pair again.
(Pairing again on the same `LAMPOS_HOME` after a restart was not tested; if `lamp hello` fails, delete `$LAMPOS_HOME` and pair again.)

Wait for the person to walk in (the by-hand start's `--stand-in --walk 30,40` sets when: 30 s; in the container nobody walks in by itself, so say "hey lamp" to the page's microphone or use its buttons): the lamp nods a greeting and the app prints what it would hand to OpenClaw.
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
| `app/watcher.py` | an app that reacts to what happens in the room (a person arrives) with a quick move of its own, and hands thinking to OpenClaw | the reaction **yes** (run on a virtual lamp: `lamp-sim people 1` made the lamp nod its greeting and the app printed "[coming]"); handing a task to OpenClaw uses the lamp's `agent.task` op: **in the pinned SDK** (`sim-2/mujoco-try` has merged `lamp-voice`) and in stable with the next promote; it needs the `agent` grant (never pre-ticked). On the virtual lamp started by hand with `lamp-sim run ... --tasks` the brain is a **stand-in** that only shows the shape of the events |
| `app/think.py` | **your own program does the thinking**: a person arrives, it asks a model on the team's relay key for a one-line greeting, the lamp lights, says it and nods (no OpenClaw needed) | **yes** (the relay answered in about 1 s; the lamp part on the fake lamp: `tests/test_think.py`) |
| `examples/lamp-only/` | the smallest lamp program, Python and JavaScript, no brain: connect, say, gesture, light, look, `person.facing`, refusals | **yes**, checked on the virtual lamp |
| `examples/notes-taker/` | **example 1:** gathers what the lamp noticed (arrivals, sounds, the air, what it said), packs one plain-text brief, and asks the lamp's brain to describe it and write it to the owner's notes (`agent.task`) | the brief **yes** (run on the MuJoCo lamp); the hand-over uses `agent.task`, in the pinned SDK (stable with the next promote): it calls it against the virtual lamp's **stand-in brain** (`lamp-sim run ... --tasks`: the events' shape, "no real agent ran") and the fake lamp; a real OpenClaw answers on a real lamp, and on the virtual lamp only once OpenClaw runs in the container (not yet) |
| `examples/02-coming/` | example 2: to be defined | placeholder |
| `tests/`, `examples/lamp-only/js/test/` | smoke tests against the fake lamp (fast, no hardware) | **yes** |

**Pinned to** the lampOS ref in `SDK_TAG` (today the integration branch `sim-2/mujoco-try`). The SDKs are not on PyPI or npm yet, so `scripts/setup.sh` clones that tag
into `.vendor/` and installs from it. Needs Python 3.10+ with venv, git and git-lfs; Node 20+ for the JavaScript SDK (OpenClaw itself: Node 24.16+).

## Start the lamp without the 3D page

`target/debug/lamp-sim run "$LAMP_DIR" --bin-dir target/debug --listen 127.0.0.1:$PORT &` (from `.vendor/lampOS/lampOS`, after the build of step 1; `$LAMP_DIR` under a private `~/.lampsim`, not `/tmp`).
Camera, microphone and NPU are off unless you start it with them. `kill` it and delete `$LAMP_DIR` to stop. The tag builds and runs this way (checked in a fresh folder on Linux, and on macOS 26, Apple silicon).

**On macOS:** it builds and runs, pairs, speaks, gestures, lights and sends `person.arrived`, but every `look` (a head turn) is refused with `no_lease`. lamp-body lets only lamp-control hold the body, and knows its
caller only on Linux (`crates/ipc/src/caller.rs`, `SO_PEERCRED`), so on a Mac it refuses; this is a gap in lampOS, not in the template, and the apps catch the refusal and carry on.
macOS has no `timeout`; use `perl -e 'alarm 20; exec @ARGV' CMD` in scripts. (Checked on the lamp started with `lamp-sim run`; the 3D-page command `virtual-lamp.js` was not tried on a Mac.)

## OpenClaw drives the lamp

Follow `openclaw/README.md` (install OpenClaw, put `openclaw.json.example` in its config, `openclaw mcp probe`, give it a model), then the prompts in
`openclaw/prompts.md`: the lamp's light, body and voice answer on the virtual lamp.

## Thinking in your own program

OpenClaw is the lamp's brain in this template, but it is not needed for a lamp that thinks: your own program can ask a model and drive the lamp with the answer.
`app/think.py` is the smallest one: when a person arrives, it asks the model for a one-line hello that fits the time of day, and the lamp lights warm at once, says the line and nods.

```sh
.venv/bin/python -u app/think.py            # waits for a person to arrive (once a minute at most)
.venv/bin/python -u app/think.py --once     # one greeting now, then exit
```

It needs the team's relay key (step 2: `lamp-sim keys set relay`), which it reads from the same key file the virtual lamp's voice uses (`~/.lampos-virtual/keys/voice-keys.toml`, `[relay] key`; or `LAMPOS_VOICE_KEYS_FILE`).
The key is **never printed, logged or put in a command line**: it goes only to the relay, over https, as the lamp's own voice sends it. Do the same in your own code: read it from the file, send it as the bearer token, keep it out of `print`.

How it asks, so you can change it (`ask()` and `greeting()` in the file):
- the relay's chat is OpenAI-compatible: `POST https://campaign-api.autonomous.ai/api/v1/ai/v1/deepseek/chat/completions`, `Authorization: Bearer <key>`, a JSON body with `model` `deepseek-flash`, `messages`, `stream: false` and `thinking: {"type": "disabled"}` (an answer now, not a long think);
- it sends its own `User-Agent`: the relay's edge refuses Python's default one (403, "error code: 1010");
- the call runs off the event loop (`asyncio.to_thread`), so the lamp keeps answering while the model thinks (about a second);
- the lamp's light comes at once, before the model answers: the lamp noticed. If the relay is down or refuses the key, the program says so (without the key) and the lamp stays quiet;
- the model's line is cut to one short line, so a long or marked-up answer is not read out.

Change `greeting()` for another reaction, or call `ask(relay, system, user)` from your own handlers (a sound, the air, a note) and drive the lamp with the answer.

## Run the other apps

```sh
.venv/bin/python -u app/watcher.py                      # greets a person who arrives, once a minute at most
.venv/bin/python -u app/think.py                        # the same, but your program asks the relay's model for the line (see "Thinking in your own program")
lamp-sim people 0 "$LAMP_DIR"; sleep 6; lamp-sim people 1 "$LAMP_DIR"    # make someone arrive: an arrival needs 5 s of nobody first
(cd examples/lamp-only/js && node app.mjs --once)       # the JavaScript twin
LAMPOS_HOME=$LAMPOS_HOME ./scripts/check-virtual.sh     # both lamp-only apps, once, on the virtual lamp
.venv/bin/pytest -q                                     # smoke tests on the fake lamp
```

**Stopping an app:** Ctrl-C in the terminal it runs in. One you started in the background: stop it by its own process id (`kill %1`, or the pid you noted), never `pkill -f 'name'` or `killall`: the pattern matches its own shell and other people's programs on a shared computer.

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

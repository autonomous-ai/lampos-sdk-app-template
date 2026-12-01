# Lamp app template: a hackathon starter built around OpenClaw

A starting point for an app that runs on a **lampOS lamp**, written with the lampOS SDK. The lamp is a small robot desk lamp: a head
that turns, a ring of 32 lights, a voice, a camera and a microphone (each only with the owner's grant). **OpenClaw is the brain**;
the lamp is its body. For now the target is the **virtual lamp**: the real lamp's software, running on your computer.

| piece | what | works today? |
|---|---|---|
| `openclaw/` | OpenClaw drives the lamp through **lamp-mcp** (35 tools: light, say, gesture, look, move, notes...) | **yes** (wiring checked with a stand-in model; a real model needs your key) |
| `app/watcher.py` | an app that reacts to what happens in the room (a person arrives) with a quick move of its own, and hands thinking to OpenClaw | the reaction **yes** (run on a virtual lamp: `lamp-sim people 1` made the lamp nod its greeting and the app printed "[coming]"); handing a task to OpenClaw is **coming** (needs the lamp's `agent.task` op, not in the pinned SDK; the app says "[coming]") |
| `examples/lamp-only/` | the smallest lamp program, Python and JavaScript, no brain: connect, say, gesture, light, look, `person.facing`, refusals | **yes**, checked on the virtual lamp |
| `tests/`, `examples/lamp-only/js/test/` | smoke tests against the fake lamp (fast, no hardware) | **yes** |

**Pinned to** the lamp-voice tag `lampos-lamp-voice-17097` (`SDK_TAG`). The SDKs are not on PyPI or npm yet, so `scripts/setup.sh` clones that tag
into `.vendor/` and installs from it. Needs Python 3.10+, Node 20+ (OpenClaw itself: Node 24.16+), git.

## 0. Install

```sh
git clone https://github.com/danieltran-hub/lampos-sdk-app-template.git lamp-app-template && cd lamp-app-template
./scripts/setup.sh        # the SDKs and lamp-mcp into .venv/ and the JavaScript SDK into examples/lamp-only/js/node_modules
.venv/bin/pytest -q       # the smoke tests, against the fake lamp
```

## 1. Start the virtual lamp

**One command** (Linux): `tools/virtual-lamp.sh` of a lampOS checkout builds the lamp's parts once (about 25 minutes the first time, cached after),
then starts the lamp, its 3D page and a try-it panel and prints one page address. On a Mac, the same lamp in a container: `tools/virtual-lamp-docker.sh`,
which also writes the pairing for programs on your computer into `~/.lampos-virtual` (`export LAMPOS_HOME=~/.lampos-virtual/sdk`).
**Both scripts are not merged into lamp-voice yet**: until they are, use the by-hand start below.

**By hand (works today, Linux):** from the lampOS folder of a lamp-voice checkout (`.vendor/lampOS/lampOS` after setup):

```sh
cargo build -p lamp-sim -p lamp-body -p lamp-control -p lamp-skills      # lamp-skills matters: without it a skill push is refused
mkdir -m 700 -p ~/.lampsim       # not /tmp: the lamp refuses a lock folder under a world-writable parent
target/debug/lamp-sim run ~/.lampsim/demo --bin-dir target/debug --listen 127.0.0.1:7741 &
```

Camera, microphone and NPU are off unless you start it with them. Stop it with `kill` and delete `~/.lampsim/demo`.
(Checked with lamp-sim, lamp-body, lamp-control and lamp-skills built from a newer lamp-voice than the pinned tag; a build from the tag itself is not checked.)

## 2. Pair this computer with it

```sh
LAMP_SIM=path/to/target/debug/lamp-sim ./scripts/pair-virtual.sh ~/.lampsim/demo 7741
export LAMPOS_HOME=$HOME/.lampos-template      # the folder it printed; everything below uses it
.venv/bin/lamp hello                           # lists the grants this computer was given
```

The one-time code and pin are never printed. The pairing is named **`openclaw`**: a plain word (letters, digits, `_`, `-`); other names show as
"a name the door doesn't write". A lamp may refuse any call (`no_grant`, `rate`, `busy`, `private`, `quiet_hours`...): that is normal, so the
apps catch it.

## 3. OpenClaw drives the lamp

Follow `openclaw/README.md` (install OpenClaw, put `openclaw.json.example` in its config, `openclaw mcp probe`, give it a model), then the prompts in
`openclaw/prompts.md`: the lamp's light, body and voice answer on the virtual lamp.

## 4. Run the apps

```sh
.venv/bin/python -u app/watcher.py             # -u: prints show at once when piped; greets a person who arrives, once a minute at most
lamp-sim people 1 ~/.lampsim/demo              # make someone arrive on the virtual lamp (path as in step 1)
.venv/bin/python examples/lamp-only/python/app.py --once
(cd examples/lamp-only/js && node app.mjs --once)
LAMPOS_HOME=$LAMPOS_HOME ./scripts/check-virtual.sh   # the second check: both lamp-only apps, once, on the virtual lamp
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

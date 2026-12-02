# What runs today and what waits

| piece | what | works today? |
|---|---|---|
| `openclaw/` | OpenClaw drives the lamp through **lamp-mcp** (35 tools: light, say, gesture, look, move, notes...) | **yes** (OpenClaw runs in the virtual lamp on the team's relay key and has the lamp's say, light and look through lamp-mcp on a pairing of its own; saying "ask the agent to ..." to the lamp hands the work over, the full spoken yes-and-answer loop is not proven yet; a real lamp needs its own model key) |
| `app/watcher.py` | an app that reacts to what happens in the room (a person arrives) with a quick move of its own, and hands thinking to OpenClaw | the reaction **yes** (run on a virtual lamp: `lamp-sim people 1` made the lamp nod its greeting and the app handed OpenClaw its task, or said it would); handing a task to OpenClaw uses the lamp's `agent.task` op: **in the pinned SDK** (`sim-2/mujoco-try` has merged `lamp-voice`) and in stable with the next promote; it needs the `agent` grant (never pre-ticked). In the container the brain is the real OpenClaw; on a lamp started by hand with `lamp-sim run ... --tasks` it is a stand-in that only shows the shape of the events |
| `app/think.py` | **your own program does the thinking**: a person arrives, it asks a model on the team's relay key for a one-line greeting, the lamp lights, says it and nods (no OpenClaw needed) | **yes** (the relay answered in about 1 s; the lamp part on the fake lamp: `tests/test_think.py`) |
| `examples/lamp-only/` | the smallest lamp program, Python and JavaScript, no brain: connect, say, gesture, light, look, `person.facing`, refusals | **yes**, checked on the virtual lamp |
| `examples/notes-taker/` | **example 1:** gathers what the lamp noticed (arrivals, sounds, the air, what it said), packs one plain-text brief, and asks the lamp's brain to describe it and write it to the owner's notes (`agent.task`) | the brief **yes** (run on the MuJoCo lamp); the hand-over uses `agent.task`, in the pinned SDK (stable with the next promote): a real OpenClaw answers in the container and on a real lamp (the steps and the answer text come back in `task.done`); a lamp started by hand with `lamp-sim run ... --tasks` has the **stand-in brain** (the events' shape, "no real agent ran"), and the fake lamp answers in the tests |
| a **camera app** (the `camera` grant) | an app that reads the lamp's camera | **yes** on the container: the door relay lets a program on the host reach the camera; ask for it with `scripts/lamp.sh pair --grants ...,camera` and click "camera wall" on the page |
| `examples/02-coming/` | example 2: to be defined | placeholder |
| `tests/`, `examples/lamp-only/js/test/` | smoke tests against the fake lamp (fast, no hardware) | **yes** |


**Pinned to** the lampOS ref in `SDK_TAG` (today the integration branch `sim-2/mujoco-try`). The SDKs are not on PyPI or npm yet, so `scripts/setup.sh` clones that tag
into `.vendor/` and installs from it. Needs Python 3.10+ with venv, git and git-lfs; Node 20+ for the JavaScript SDK (OpenClaw itself: Node 24.16+).

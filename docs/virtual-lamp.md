# The virtual lamp, in detail

The virtual lamp is the real lamp's software on your computer; its body is a MuJoCo physics simulation in a small room. `SDK_TAG` names the lampOS branch this template is tested against (`sim-2/mujoco-try`, an integration branch with the MuJoCo lamp, until it is in a stable tag).

## In a container (Mac and Linux)

```sh
tools/virtual-lamp-docker.sh --build --body mujoco      # builds the image (20 to 25 minutes the first time), starts the lamp, prints the page address and a pairing line
```

**Run it in `.vendor/lampOS/lampOS`**, where step 1 of the quick start left you (in a new terminal `cd` there first: the template's own folder has no `tools/`). `--build` may stand anywhere among the arguments. `--build` tags the image `lampos-virtual:local`; `LAMPOS_VIRTUAL_IMAGE=<tag>` names the image to build or run instead. It compiles with as many jobs as the memory Docker has allows (one per 3 GB: two on Docker Desktop's default 6 GB), so nothing needs setting; `LAMPOS_BUILD_JOBS=N` only overrides it. Leave it running: Ctrl-C stops it and removes the container. It prints the page address, `http://localhost:PORT/` (no key: the page answers only to this computer, and only to its own address; open it there), then the
pairing line of quick-start step 4, the same command a real lamp takes. Ports taken? `LAMPOS_DOOR_PORT=N LAMPOS_PAGE_PORT=N`.

**The page** is a few plain buttons (no STOP: that stays on a real lamp). Its corner has "add a computer", which prints a new pairing line. The page is also the lamp's microphone and speaker (the browser asks for the microphone once; the real voice needs [the relay key](relay-key.md)), and the room's camera wall is the browser's camera, only when you click "camera wall" and the browser allows it: the picture is drawn on the wall and kept nowhere. The container has no host camera or microphone of its own. The lamp's body is the real one with a real V1 lamp's reach, and its voice rides out hiccups as a real lamp's does.
**The camera:** the lamp's voice answers "look at this" from the lamp's own picture only when the lamp has its camera on (`tools/virtual-lamp.sh --camera`, or the host's camera for `lamp-sim --camera`); otherwise the eye is shut and the voice says so. A program of yours that wants the lamp's picture (`camera.snapshot`) is paired with the `camera` grant: `--grants body,light,look,camera` when you pair.

## On Linux, without a container (Rust, Python 3.10+, Node 20+, EGL or OSMesa; about 7.5 GB; a cold build was 6 minutes on a free 20-core laptop):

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
(`tools/virtual-lamp.sh --body mujoco` is the one-command Linux twin of the container line.)

The physics is **not physics-true**: masses, friction and the camera mount are estimates, and the yaw, shoulder, elbow and roll directions are not measured on a real lamp. The body's reach is a real V1 lamp's (lamp-75c9's servo spans and its reach map around the virtual lamp's home), so a far move is refused as it is on that lamp.

**Already set up and the lampOS branch moved?** `./scripts/update.sh` fetches `SDK_TAG` into `.vendor/lampOS` again, pulls the 3D model (git-lfs) and reinstalls the JavaScript SDK (the setup clone is `--depth 1` and never updates by itself); then rebuild the lamp as above.

## Start the lamp without the 3D page

Camera, microphone and NPU are off unless you start it with them. `kill` it and delete `$LAMP_DIR` to stop.

**On macOS:** it builds and runs, pairs, speaks, gestures, lights, turns its head (`look`) and sends `person.arrived`. (Head turns were refused with `no_lease` on a Mac until lampOS named a caller there; that fix is in `sim-2/mujoco-try`, the branch `SDK_TAG` names.) The lamp speaks through the Mac's `say`: `lamp-sim run --real-voice` is refused on a Mac (lampOS #6811), with or without a relay key.
**A Mac without the container** runs the Linux lines above too (checked on macOS 26, Apple silicon, at `sim-2/mujoco-try`), with two changes: `MUJOCO_GL=cgl` in place of `egl`, and a Python that MuJoCo has a wheel for (`python3.12 -m venv tools/mujoco/.venv` worked; the newest Python may have none yet). `tools/virtual-lamp.sh` itself still refuses a Mac.
macOS has no `timeout`; use `perl -e 'alarm 20; exec @ARGV' CMD` in scripts. (Checked on the lamp started with `lamp-sim run`.)

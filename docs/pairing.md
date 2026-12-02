# Pairing, in detail

The virtual lamp pairs **exactly like a real lamp**: `lamp pair CODE --pin PIN --host HOST --port PORT --name NAME`. The code is 8 digits and lives 5 minutes; the pin is 64 hex characters.
It is shown to you and nowhere else (not in a log, not in a file).

**Container (Mac, Linux):** the start printed the line. For a new one (name it for your program, e.g. `my-app`):

```sh
scripts/lamp.sh pair --name my-app                  # run in the template's folder; prints:  lamp pair 12345678 --pin <64 hex> --host 127.0.0.1 --port 7731 --name my-app
```

(`tools/virtual-lamp.sh pair` is the same for the native launcher. The page's corner has an "add a computer" button that shows the same line.) Run the printed line where the SDK is, in this folder
(it is the `lamp` of the SDK install), into a pairing folder of its own:

```sh
export LAMPOS_HOME=$HOME/.lampos-template                  # this template's pairing folder (it is also what lamp-mcp and OpenClaw read)
.venv/bin/lamp pair 12345678 --pin <64 hex> --host 127.0.0.1 --port 7731 --name my-app    # paste YOUR printed line, with .venv/bin/ in front
```

(Your agent can run both commands itself: the code and pin stay on this computer. `scripts/pair-lamp.sh HOST [PORT]` does the second with hidden prompts for the code and the pin, if you would rather type them; `scripts/check-lamp.sh` shows which lamp this computer is paired with. For a real lamp see [real-lamp.md](real-lamp.md). The port is the lamp's own, 7731; a virtual lamp started with `LAMPOS_DOOR_PORT` prints the port to use.)

**Linux by hand (`lamp-sim run`):** there is no launcher, so ask the lamp for a code and give its two values to the same command:

```sh
.vendor/lampOS/lampOS/target/debug/lamp-sim code "$LAMP_DIR" --bin-dir .vendor/lampOS/lampOS/target/debug --grants body,light,speak,speech,look,hear,sound,air,device,notes,skills
# prints {"code":"12345678","pin":"<64 hex>"}; then:  .venv/bin/lamp pair CODE --pin PIN --host 127.0.0.1 --port "$PORT" --name my-app
```

Then:

```sh
.venv/bin/lamp hello                        # lists what this computer may do
.venv/bin/python -u app/watcher.py        # your first app: it waits; when the person walks into the room it nods a greeting
```

The default grants are body, light, speak, speech, look, hear, sound, air, device, notes and skills: **no camera, microphone or speaker** (add `--grants a,b,...` to `scripts/lamp.sh pair`, the command that makes the code; `lamp pair` has no `--grants`) and **no `agent`**,
which the notes-taker example needs for `agent.task` (it is never pre-ticked: ask with `--grants` on `scripts/lamp.sh pair`, listing the defaults too). A restarted virtual lamp has a new certificate and pin: pair again, into the same `LAMPOS_HOME` (the new pairing replaces the old one; tested). If `lamp hello` still fails, run `.venv/bin/lamp unpair` first and pair again.

Wait for the person to walk in (the by-hand start's `--stand-in --walk 30,40` sets when: 30 s; in the container nobody walks in by itself, so say "hey lamp" to the page's microphone or use its buttons): the lamp nods a greeting and the app prints what it would hand to OpenClaw.
Open `app/watcher.py` (about 50 lines) and change it: that is your first app. The smallest lamp programs (say, gesture, light, look; Python and JavaScript) are in `examples/lamp-only/`:
`.venv/bin/python examples/lamp-only/python/app.py --once`. A lamp may refuse any call (`no_grant`, `rate`, `busy`, `private`...): that is normal, the examples catch it.

**Forget a pairing:** `.venv/bin/lamp unpair [LAMP_ID]` (the only paired lamp when no id is given) removes it from this computer's `LAMPOS_HOME`; the lamp still lists this computer until its owner removes it in the app. It needs the lampOS branch `SDK_TAG` names to have `lamp unpair` (it has, from `a9d76cc0f5` of `sim-2/mujoco-try`; run `./scripts/update.sh` if it says it does not know the command).

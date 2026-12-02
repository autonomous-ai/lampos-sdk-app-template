# Run the other apps, and test without a lamp

```sh
.venv/bin/python -u app/watcher.py                      # greets a person who arrives, once a minute at most
.venv/bin/python -u app/think.py                        # the same, but your program asks the relay's model for the line (see [think.md](think.md))
scripts/lamp.sh sim people 0; sleep 6; scripts/lamp.sh sim people 1    # make someone arrive (an arrival needs 5 s of nobody first). Also: sim air co2_ppm=1500, sim sound door, and sim hear "good night lamp" (see below)
(cd examples/lamp-only/js && node app.mjs --once)       # the JavaScript twin
LAMPOS_HOME=$LAMPOS_HOME ./scripts/check-virtual.sh     # both lamp-only apps, once, on the virtual lamp
.venv/bin/pytest -q                                     # smoke tests on the fake lamp
```

**`sim hear "..."` reaches only your apps' `phrase.heard` event** (what `app/watcher.py`-style programs subscribe to). It does **not** talk to the lamp: the voice and OpenClaw do not hear it. To talk to the lamp, say "hey lamp" to the page's microphone, or use the page's buttons.

**Stopping an app:** Ctrl-C in the terminal it runs in. One you started in the background: stop it by its own process id (`kill %1`, or the pid you noted), never `pkill -f 'name'` or `killall`: the pattern matches its own shell and other people's programs on a shared computer.

## The fake lamp, for unit tests

`lamp fake --everything` (give it its own `LAMPOS_HOME`) and `lampos.testing.FakeLamp` / `lampos/testing` in JavaScript are a lamp that
answers the protocol and records what it was asked. The smoke tests use them. It is not the lamp's software: no body, no light, no voice.

## A real lamp

The owner turns developer access on in the lamp's app and gives you a code: `lamp pair CODE --pin PIN --host HOST --name my-app`. The owner
chooses the grants; the person at the lamp always wins (a hand on the head, "stop", privacy or sleep takes the body back).

## What to fill in

`REQUIREMENTS.md`, `RULES.md` and `EXPECTATIONS.md` are stubs for the project's owner to fill in. Nothing in them is decided yet.

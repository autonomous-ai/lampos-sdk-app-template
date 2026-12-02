# The same apps on a real lamp

Two ways to run on a real lamp, both fine: keep the app on your computer and drive a paired lamp ([this page](real-lamp.md)), or ship it onto the lamp ([ship an app](ship-an-app.md)) so it runs when your computer is off.

The apps in this template (`app/watcher.py`, `app/think.py`, `examples/notes-taker`, `examples/lamp-school/play_moves.py`, `examples/lamp-only`) run **unchanged** on the virtual lamp and on a real lamp. They never name a lamp: they use the one this computer is paired with. The only thing that differs is the pairing folder, `LAMPOS_HOME`: one folder per lamp.

```sh
export LAMPOS_HOME=$HOME/.lampos-real          # a folder of its own for this lamp
scripts/pair-lamp.sh lamp-xxxx.local           # asks for the code and the pin, hidden
scripts/check-lamp.sh                          # which lamp, what each app can do on it
.venv/bin/python -u app/watcher.py             # the same command as on the virtual lamp
```

## What the person with the lamp does, once

0. **Wake the lamp.** A sleeping lamp (folded, voice muted) refuses to move or speak until a hand taps its head. The apps say "asleep" and carry on.
1. **In the app: developer access on.** The lamp's door is off until the owner turns this on; nothing listens before.
2. **In the app: add a developer computer.** Tick the grants: `body, light, speak, look, hear, sound, air, notes, speech`, and `agent` only if you want to hand OpenClaw a task (see below). No camera, microphone or speaker unless an app needs one. The app shows 8 digits and a long pin; both live 5 minutes and work once.
3. **On this computer: `scripts/pair-lamp.sh lamp-xxxx.local`.** Type the name or address, then the code and the pin at the hidden prompts. Nothing is echoed or written down. (Or give the code and pin to your agent: it runs `.venv/bin/lamp pair CODE --pin PIN --host lamp-xxxx.local --name my-app` in the same `LAMPOS_HOME`. The grants are the ones ticked in the app; `lamp pair` has no `--grants`.) If `lamp-xxxx.local` is not found (some Wi-Fi networks do not carry it), use the lamp's IP address.

The commands in detail (virtual lamp and real lamp alike) are in [pairing.md](pairing.md). To forget a pairing: `.venv/bin/lamp unpair [LAMP_ID]` (the only paired lamp when no id is given). It removes it from this computer's `LAMPOS_HOME`; the lamp still lists this computer until its owner removes it in the app. It needs the lampOS branch `SDK_TAG` names to have `lamp unpair`: run `./scripts/update.sh` if it says it does not know the command.

The computer must be on the lamp's own network: the door takes connections only from there (a router's guest or isolated Wi-Fi does not work). The camera and microphone grants are held to the same rule.

## What differs on a real lamp

| | virtual lamp | real lamp |
|---|---|---|
| host, port | what the launcher printed (`127.0.0.1`, a port) | `lamp-xxxx.local`, 7731: kept by the pairing |
| who arrives, what is heard, the air | `sim people 1`, `sim hear ...`, `sim air ...` | the lamp's own camera, ears and sensor: real people, slower |
| `agent.task` (hand OpenClaw a task) | works in the container | **depends on the lamp's setting**: see below |
| a sleeping lamp | none | tap its head first |

## `agent.task` depends on the lamp

Handing a task to the lamp's agent works only on a lamp that takes tasks from a computer **and** has OpenClaw as its agent. A stock product lamp does not take them from a computer (a task should not start without the person's spoken yes), and a lamp whose agent is Hermes refuses it too. The apps then print `would ask OpenClaw: '<the task>'` with the reason, and carry on; nothing else changes. Whether a lamp takes them is the owner's setting, not something an app can switch on.

## Check, then run

`scripts/check-lamp.sh` is read-only (it starts no task, moves nothing): it shows which lamp you are paired with, whether it is asleep, which grants are missing for which app, and what the hand-over will do. Not paired, or the door is off: it says so and what to do.

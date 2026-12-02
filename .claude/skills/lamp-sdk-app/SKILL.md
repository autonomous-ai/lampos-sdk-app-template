---
name: lamp-sdk-app
description: >-
  Use when writing or changing a program that talks to the lamp with the lampOS SDK (Python or JavaScript): connecting, listening to events, calling light, look, gesture, say, move, the grants each needs, and testing on the fake lamp. Start from app/watcher.py.
---

# Building an app with the lamp SDK

The pattern is `app/watcher.py` (about 50 lines): connect, subscribe to an event, answer at once with a small move, and pass anything that needs thinking to OpenClaw. **Read the SDK's own README before using a call you are not sure of:** `.vendor/lampOS/lampOS/sdk/python/README.md` (JavaScript twin: `sdk/js/README.md`). Do not guess names.

```python
import asyncio
from lampos import Lamp
from lampos.errors import LampError

async def main():
    async with await Lamp.connect() as lamp:          # uses the pairing in LAMPOS_HOME
        async def arrived(event):
            try:
                await lamp.gesture("greeting")
            except LampError as refused:               # no_grant, private, busy, rate...
                print(f"not now: {refused}")
        await lamp.on("person.arrived", arrived)       # needs the `look` grant
        await lamp.wait_closed()

asyncio.run(main())
```

Run it with `.venv/bin/python -u app/yourapp.py`.

## Events (`await lamp.on(name, handler)`) and the grant each needs
`person.arrived` / `person.left` / `person.facing` / `hand`: `look`. `phrase.heard` (only phrases you register with `phrases=[...]`; never what else was said): `hear`. `sound.heard`: `sound`. `air.changed`: `air`. `body.state`: `body`. `touch`, `button`, `time`, `lamp.changed`: none. The lamp tells a program that someone arrived, never who.

## Calls
`light(colour, level, for_ms, pattern)` (a light lasts 30 s at most: `hold = await lamp.hold_light("orange", 3)` keeps one on, and `hold.stop()` ends it: `stop()` is a plain call, never `await` it); `light_off`; `light_rgb`; `ring(pixels)`; `gesture(name)`; `look(at=..., wait=True)` and `follow_hand()` (a look needs a body lease: `async with lamp.lease("body", why="..."):`); `move_poses`; `say(text)`; `sound`; `air()`; `notes`; `agent_task(text)` (see `lamp-openclaw`). `lamp.get("presence", "lamp")` reads state. A program stays connected while its light shows; stop an app with Ctrl-C, or in the background by its own pid (`kill`), never `pkill -f`; closing gives the lamp's own light back at once.

**A look is held to the lamp's reach, on the virtual lamp as on a real one.** A plain `look` stays near the pose (yaw about 22 degrees, so `look(yaw=60)` ends at 22 and its `done` says `clamped: true`): it suits a glance. For a far look use `joints(lease, ms, yaw=..., pitch=...)` from home, which goes as far as the reach map allows. That is not a broken lamp.

## Grants
The owner (the person pairing) decides: `body`, `light`, `speak`, `look`, `hear`, `sound`, `air`, `notes`, ... The camera, microphone, speaker and `agent` are never given unless asked (`--grants` on the lamp's `pair` command, `scripts/lamp.sh pair --grants ...`; on a real lamp, the owner's ticks). `.venv/bin/lamp hello` lists the grants. A call without its grant is refused `no_grant`: say so and tell the person to pair again with it.

## Refusals are normal
`LampError` (codes such as `no_grant`, `private`, `busy`, `rate`, `no_lease`): the lamp says no on purpose. Catch it, say one line, carry on. Never retry in a tight loop: the person at the lamp always wins (a hand on the head, "stop", privacy, sleep).

## The same in JavaScript
`import { Lamp, LampError } from 'lampos'` (see `examples/lamp-only/js/app.mjs`). The calls are camelCase; the **events' fields stay snake_case** (`event.co2_ppm`, `event.lamp_state`).

| Python | JavaScript |
|---|---|
| `async with await Lamp.connect() as lamp:` ... `await lamp.wait_closed()` | `const lamp = await Lamp.connect();` ... `await lamp.closed();` ... `await lamp.close()` |
| `await lamp.on("phrase.heard", h, phrases=[...])` | `await lamp.on('phrase.heard', h, { phrases: [...] })` |
| `light(colour, level, for_ms, pattern)` | `lamp.light(colour, level, forMs, pattern)` |
| `hold = await lamp.hold_light("orange", 3)`; `hold.stop()` | `const hold = await lamp.holdLight('orange', 3); hold.stop();` (plain call, no `await`) |
| `light_off(for_ms=...)`, `light_rgb(rgb, for_ms=...)`, `ring(pixels, for_ms=...)` | `lightOff({ forMs })`, `lightRgb(rgb, { forMs })`, `ring(pixels, { forMs })` |
| `async with lamp.lease("body", why=...):` ... `await lamp.look("ahead", wait=True)` | `await lamp.withLease(['body'], async () => { await lamp.look('ahead', { wait: true }); }, { forMs, why })` |
| `follow_hand()` | `const following = await lamp.followHand().start(); ... await following.stop();` or `lamp.withHand(async (following) => {...})` |
| `move_poses(poses, hold_ms=400)` | `movePoses(poses, { holdMs: 400 })` |
| `await lamp.agent_task(text)` | `await lamp.agentTask(text)` |
| `except LampError as refused:` (`refused.code`) | `catch (refused) { if (!(refused instanceof LampError)) throw refused; ... refused.code }` |

`air()`, `get(...)`, `gesture(name, { wait })` and `say(text, { wait })` are spelled the same. For any other call read `.vendor/lampOS/lampOS/sdk/js/README.md`.

## Test without a lamp
`lamp fake --everything` (give it its own `LAMPOS_HOME`) starts a fake lamp that records what it is asked; `lampos.testing.FakeLamp` does the same inside a test (`tests/` shows how: `.venv/bin/pytest -q`). `examples/lamp-only/` has the smallest programs, Python and JavaScript.

"""Greeter: an app that runs ON the lamp (examples/ship-an-app).

It is the same idea as app/watcher.py (nod when a person arrives), changed in the four ways an installed app needs:

  1. It connects with `Lamp.connect_app()`, not `Lamp.connect()`: an installed app has no pairing, key or token;
     the lamp knows it by its own process and gives it the grants in app.json.
  2. It asks only for what app.json lists (body, light, look). There is no `agent` grant for an app, so it cannot
     hand a task to OpenClaw the way watcher.py does.
  3. It uses only Python's standard library and `lampos`: the lamp runs it isolated (`python3 -I`), with its own `src`
     folder and the lamp's copy of the SDK on the path, so nothing from your .venv is there.
  4. It never prints a secret or waits on a person: it answers at once and carries on when the lamp says no.
"""

import asyncio
import time

from lampos import Lamp
from lampos.errors import LampError

GREET_EVERY_S = 60  # a lamp that twitches at every face reads as a machine


async def run(lamp: Lamp, *, stay: bool = True) -> None:
    last = float("-inf")

    async def arrived(event: dict) -> None:
        nonlocal last
        if time.monotonic() - last < GREET_EVERY_S:
            return
        last = time.monotonic()
        try:
            await lamp.gesture("greeting")
            await lamp.light("warm", 3, 4000)
        except LampError as refused:  # private, asleep, busy, rate: the lamp said no on purpose
            print(f"not now: {refused}", flush=True)

    await lamp.on("person.arrived", arrived)  # needs the `look` grant
    if stay:
        await lamp.wait_closed()


async def main() -> None:
    async with await Lamp.connect_app() as lamp:
        await run(lamp)


if __name__ == "__main__":
    asyncio.run(main())

"""A minimal lamp app in Python: connect, say, gesture, light, look, react to a face, handle refusals.

Run it (a lamp must be paired: see README.md):   .venv/bin/python examples/lamp-only/python/app.py [--once]
"""

import asyncio
import sys

from lampos import Lamp
from lampos.errors import LampError


async def politely(what: str, call):
    """Run one lamp call. A refusal is normal (the lamp is the person's): say so and carry on."""
    try:
        answer = await call
        print(f"ok: {what}", flush=True)  # the lamp took it
        return answer
    except LampError as refused:  # refused.code: no_grant, rate, busy, private, quiet_hours...
        print(f"not now ({what}): {refused}", flush=True)
        return None


async def run(lamp: Lamp, *, stay: bool = True) -> None:
    print("grants:", sorted(lamp.grants), flush=True)
    await politely("say", lamp.say("Hello, I am your app.", wait=True))
    await politely("gesture", lamp.gesture("greeting", wait=True))
    await politely("light", lamp.light("warm", 3, 3000))
    try:
        async with lamp.lease("body", for_ms=10_000, why="template app"):  # a look needs the body
            await lamp.look(yaw=20, pitch=5, wait=True)
            await lamp.look("ahead", wait=True)
        print("ok: look (turned the head, then back)", flush=True)
    except LampError as refused:
        print(f"not now (look): {refused}", flush=True)

    async def facing(event: dict) -> None:
        if event.get("facing"):  # someone looks at the lamp
            await politely("gesture", lamp.gesture("nod"))

    await politely("on person.facing", lamp.on("person.facing", facing))  # needs the `look` grant
    print("done" if not stay else "listening for person.facing; Ctrl-C to stop", flush=True)
    if stay:
        await lamp.wait_closed()


async def main() -> None:
    async with await Lamp.connect() as lamp:  # the lamp this computer is paired with
        await run(lamp, stay="--once" not in sys.argv)  # --once: do the calls, then exit


if __name__ == "__main__":
    asyncio.run(main())

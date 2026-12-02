"""The starter app: it watches the lamp and hands the real work to OpenClaw.

The lamp is OpenClaw's body (OpenClaw drives it through lamp-mcp, see openclaw/). This app is the other half: it
listens to what happens in the room, answers at once with a small, natural move of its own, and passes anything that
needs thinking to the brain.

  .venv/bin/python app/watcher.py            # against the lamp this computer is paired with (LAMPOS_HOME)
  .venv/bin/python app/watcher.py --once     # waits for ONE arrival, hands it over, says done and exits
"""

import asyncio
import sys
import time

from lampos import Lamp
from lampos.errors import LampError

GREET_EVERY_S = 60  # a lamp that twitches at every face reads as a machine


async def hand_to_openclaw(lamp: Lamp, text: str) -> bool:
    """Give OpenClaw a task and hear how it goes.

    The lamp op `agent.task` (a paired computer with the `agent` grant hands the lamp's own OpenClaw a task and
    gets task.progress / task.done events) is in the pinned SDK (lampOS `lamp-voice`, merged into `sim-2/mujoco-try`); an SDK from before it has no `agent_task`, so this says so and returns False.
    What works today is the other direction: OpenClaw calls the lamp through lamp-mcp (openclaw/README.md).
    """
    task = getattr(lamp, "agent_task", None)
    if task is None:
        print(f"[agent.task is not in this SDK yet] would hand OpenClaw this task: {text!r}", flush=True)
        return False
    try:
        answer = await task(text)
    except LampError as refused:  # no_grant (the owner gives `agent`), off, rate (one a minute, 20 a day)
        why = {"no_grant": "make a new code with scripts/lamp.sh pair --grants ...,agent and pair again to hand it over",
               "off": "this lamp does not take tasks from a computer, or its agent is not OpenClaw"}.get(refused.code, str(refused))
        print(f"would ask OpenClaw: {text!r} ({why})", flush=True)
        return False
    print(f"handed to OpenClaw: task {answer['task']}", flush=True)
    return True


async def run(lamp: Lamp, *, stay: bool = True, once: bool = False) -> None:
    """Greet arrivals. stay=False only registers and returns (the tests); once=True waits for ONE arrival, handles it and returns."""
    last = float("-inf")
    handled = asyncio.Event()

    async def arrived(event: dict) -> None:
        nonlocal last
        if time.monotonic() - last < GREET_EVERY_S:
            return
        last = time.monotonic()
        try:
            await lamp.gesture("greeting")  # the lamp's own quick answer
        except LampError as refused:  # private, paused, asleep, rate...
            print(f"not now: {refused}", flush=True)
        await hand_to_openclaw(lamp, "Someone just arrived. Say a short, warm hello that fits the time of day.")
        handled.set()

    await lamp.on("person.arrived", arrived)  # needs the `look` grant
    if once:
        print("waiting for one person to arrive; Ctrl-C to stop", flush=True)
        await handled.wait()
        print("done: one arrival handled", flush=True)
    elif stay:
        await lamp.wait_closed()


async def main() -> None:
    async with await Lamp.connect() as lamp:
        await run(lamp, once="--once" in sys.argv)


if __name__ == "__main__":
    asyncio.run(main())

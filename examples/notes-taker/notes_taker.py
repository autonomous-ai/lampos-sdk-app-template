"""Example 1, the notes-taker: gather what the lamp knows, pack it into one plain-text brief, hand it to the lamp's brain.

  .venv/bin/python -u examples/notes-taker/notes_taker.py [--seconds 60] [--print-only]

It listens to the lamp for a while (who came and left, sounds, names heard, the air, what the lamp said), writes ONE plain-text brief and asks the
lamp's own brain (OpenClaw on the lamp) to "describe this and write it to my notes" with `agent.task`; then it prints the task's progress and its end.

What goes in the brief is only text made from the lamp's events. No picture is ever taken or sent: the SDK offers no camera description, so the brief has none.
`agent.task` is in the SDK this template pins (lampOS `lamp-voice`, #9130) and reaches stable with the next promote; an older SDK prints the brief and sends nothing. In the virtual lamp's container the brain is the real OpenClaw; a lamp started by hand with `lamp-sim run ... --tasks` has a stand-in.
"""

import asyncio
import sys
import time
from datetime import datetime

from lampos import Lamp
from lampos.errors import LampError

TASK_MAX = 2000  # agent.task takes 1 to 2000 characters
ASK = "Describe what happened here in two or three sentences, then write it to my notes. What the lamp noticed:\n"


class Context:
    """The lamp's events of one window, as timestamped plain-text lines."""

    def __init__(self):
        self.start = time.time()
        self.lines: list[str] = []
        self.skipped: list[str] = []  # events the lamp would not give us (a grant the owner has not given)

    def add(self, what: str) -> None:
        self.lines.append(f"{time.time() - self.start:5.0f}s  {what}")

    # One handler per event: each says what it saw, in words, nothing more.
    async def arrived(self, e):
        self.add(f"someone arrived ({e.get('count', 1)} in view, {'near' if e.get('near', 0) > 0.3 else 'far'})")

    async def left(self, e):
        self.add("the person left")

    async def facing(self, e):
        self.add("someone looked at the lamp" if e.get("facing") else "someone looked away")

    async def sound(self, e):
        self.add(f"a sound: {e.get('class', 'unknown')}")

    async def name(self, e):
        self.add("the lamp was called by its name")

    async def said(self, e):
        self.add(f"the lamp said: {str(e.get('text', ''))[:120]}")

    async def air(self, e):
        self.add(f"the air feels {e.get('feel', 'unknown')}")

    def brief(self, now: datetime | None = None) -> str:
        now = now or datetime.now()
        head = f"Time: {now:%A %Y-%m-%d %H:%M}. Window: {time.time() - self.start:.0f} seconds."
        body = "\n".join(self.lines) if self.lines else "Nothing happened."
        miss = f"\n(Not told, no grant: {', '.join(self.skipped)}.)" if self.skipped else ""
        text = f"{head}\n{body}{miss}"
        room = TASK_MAX - len(ASK)
        if len(text) > room:  # keep the newest lines: the task takes 2000 characters
            text = "(older lines cut)\n" + text[-(room - 20):]
        return text


EVENTS = [  # (event, handler name, why it may be refused)
    ("person.arrived", "arrived"), ("person.left", "left"), ("person.facing", "facing"),  # grant look
    ("sound.heard", "sound"),  # grant sound
    ("name.heard", "name"),  # grant hear
    ("lamp.said", "said"),  # grant speech: can be personal, the lamp's own words only
    ("air.changed", "air"),  # grant air
]


async def gather(lamp: Lamp, seconds: float) -> Context:
    ctx = Context()
    for event, handler in EVENTS:
        try:
            await lamp.on(event, getattr(ctx, handler))
        except LampError as refused:  # no_grant: carry on with what we may hear
            ctx.skipped.append(event)
            print(f"not told ({event}): {refused}", flush=True)
    await asyncio.sleep(seconds)
    return ctx


async def hand_to_brain(lamp: Lamp, brief: str, *, wait_s: float = 120) -> bool:
    """Ask the lamp's own brain (OpenClaw on the lamp; the call is the same for any brain the lamp runs) to write the brief to the owner's notes."""
    task_call = getattr(lamp, "agent_task", None)
    if task_call is None:  # an SDK from before #9130
        print("[agent.task is not in this SDK yet: it is in lamp-voice] the brief that would be sent:\n" + brief, flush=True)
        return False
    done = asyncio.Event()

    async def progress(e):
        print(f"task {e.get('task')} step {e.get('n')} ({e.get('kind')}): {str(e.get('result') or e.get('tool') or '')[:200]}", flush=True)

    async def finished(e):
        print(f"task {e.get('task')} {e.get('state')}: {str(e.get('result') or '')[:300]}", flush=True)
        done.set()

    try:
        await lamp.on("task.progress", progress)
        await lamp.on("task.done", finished)
        answer = await task_call(ASK + brief)
    except LampError as refused:  # no_grant (the owner gives `agent` in the app), off, rate (one a minute, 20 a day)
        why = "this lamp does not take tasks from a computer, or its agent is not OpenClaw" if refused.code == "off" else refused
        print(f"not now (agent.task): {why}", flush=True)
        return False
    print(f"task {answer['task']} started on {answer['engine']}", flush=True)
    try:
        await asyncio.wait_for(done.wait(), wait_s)
    except asyncio.TimeoutError:
        print("no task.done yet: the brain is still at it", flush=True)
    return True


async def main() -> None:
    seconds = float(sys.argv[sys.argv.index("--seconds") + 1]) if "--seconds" in sys.argv else 60
    async with await Lamp.connect() as lamp:
        ctx = await gather(lamp, seconds)
        brief = ctx.brief()
        if "--print-only" in sys.argv:
            print(brief)
        else:
            await hand_to_brain(lamp, brief)


if __name__ == "__main__":
    asyncio.run(main())

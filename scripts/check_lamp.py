"""Which lamp this computer is paired with, and what each app here can do on it. Read-only: it starts no task
and moves nothing.

  .venv/bin/python scripts/check_lamp.py

The lamp is the one in LAMPOS_HOME. The same apps run on a virtual and a real lamp; this says in plain words
which part of them that lamp will not do.
"""

import asyncio
import sys

from lampos import Lamp
from lampos.errors import LampError
from lampos.keys import Keyring

# app -> the grants it works best with (it still runs without them and says so)
APPS = [
    ("app/watcher.py", ["look", "body"], "nods at an arrival"),
    ("examples/notes-taker/notes_taker.py", ["look", "hear", "sound", "air"], "gathers what the lamp noticed"),
    ("app/think.py", ["look", "light", "speak", "body"], "greets an arrival with a line from a model"),
    ("examples/lamp-school/play_moves.py", ["body", "look", "hear"], "plays the moves you kept"),
    ("examples/lamp-only/python/app.py", ["body", "light", "speak", "look"], "the smallest program"),
]


def asleep(state: dict) -> bool:
    for part in state.values():
        if isinstance(part, dict) and (part.get("asleep") or part.get("sleeping")):
            return True
    return False


async def main() -> int:
    try:
        lamp = await Lamp.connect()
    except Exception as failed:  # not paired, door off, wrong host, wrong certificate
        print(f"cannot reach a lamp: {failed}")
        print("Not paired yet: .venv/bin/python scripts/pair_lamp.py. Paired but unreachable: the door may be off "
              "(the app's developer access), the lamp asleep or off, or its name not found on this network.")
        return 1
    async with lamp:
        known = Keyring().pairings().get(str(lamp.info.get("id")))
        host = known.host if known else ""
        kind = "a lamp on this computer (virtual)" if host in ("127.0.0.1", "localhost", "::1") else "a lamp on the network"
        print(f"{lamp.info.get('id')}: {kind}{(' at ' + host) if host else ''}; grants {', '.join(lamp.grants)}")
        try:
            state = await lamp.get("lamp", "body")
        except LampError:
            state = {}
        if asleep(state):
            print("The lamp is asleep: tap its head, or body and voice apps will say 'asleep' and carry on.")
        for path, wants, what in APPS:
            missing = [grant for grant in wants if grant not in lamp.grants]
            line = f"  {path}: {what}"
            print(line + (f" (without {', '.join(missing)}: it says so and skips that part)" if missing else ": ok"))
        if "agent" not in lamp.grants:
            print("  hand-over to OpenClaw: no agent grant (pair again with it ticked); the apps print 'would ask OpenClaw'")
        else:
            print("  hand-over to OpenClaw (agent.task): needs the lamp to take tasks from a computer and OpenClaw as its agent; "
                  "if not, the apps print 'would ask OpenClaw' with the reason and carry on")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))

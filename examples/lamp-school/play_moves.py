"""Play the moves you taught in Lamp School, on a trigger.

Lamp School (scripts/lamp-school.sh) is where a chat teaches the lamp a move. A move you keep there is a small file: `{"name", "step_ms",
"frames"}`, the body's own move format. This program is the app that ships them: it plays one when someone arrives, when the lamp is
tapped or petted, or when it hears "show me a move". A plain program: no app push, no install.

  .venv/bin/python examples/lamp-school/play_moves.py                  # against the lamp this computer is paired with (LAMPOS_HOME)
  .venv/bin/python examples/lamp-school/play_moves.py --list           # the moves it found, and which the lamp would refuse
  .venv/bin/python examples/lamp-school/play_moves.py --play big_idea  # one move, once
  .venv/bin/python examples/lamp-school/play_moves.py --moves DIR      # moves from another folder (Lamp School's exports/)

Grants: `body` for every move; `look` for the arrival, `hear` for the phrase. A grant it was not given is said in one line and skipped.
A lamp that is private, asleep, or told to stop by a hand on its head refuses a move: that is said and the program goes on.
"""

import asyncio
import itertools
import json
import pathlib
import sys
import time

from lampos import Lamp
from lampos.errors import LampError
from lampos.moves import move_why

HERE = pathlib.Path(__file__).parent
EVERY_S = 60  # a lamp that dances at every face reads as a machine: one move a minute at most, whatever the trigger
PHRASE = "show me a move"


def load(folder: pathlib.Path) -> dict[str, dict]:
    """The moves in a folder (`*.json`), by name. A file that is not a move, or one the lamp's body would refuse, is said and left out."""
    moves: dict[str, dict] = {}
    for path in sorted(folder.glob("*.json")):
        try:
            move = json.loads(path.read_text())
            frames, step = move["frames"], move["step_ms"]
            why = move_why(step, frames)
        except (OSError, ValueError, KeyError, TypeError) as bad:
            print(f"{path.name}: not a move file ({bad})", flush=True)
            continue
        if why:
            print(f"{path.name}: the lamp would refuse it: {why}", flush=True)
            continue
        moves[str(move.get("name") or path.stem)] = move
    return moves


async def play(lamp: Lamp, move: dict) -> bool:
    """One move, to its end, under a body lease (the move's length, the stand-up before the first one and the ease back after: a move from a
    folded arm takes about 5 s longer than it lasts). A refusal (private, busy, no_grant, past the lamp's reach) is one line."""
    try:
        async with lamp.lease("body", why="Lamp School move", for_ms=max(4_000, len(move["frames"]) * move["step_ms"] + 12_000)):
            await lamp.move(move["frames"], move["step_ms"], wait=True)
    except LampError as refused:
        print(f"not now ({move['name']}): {refused}", flush=True)
        return False
    print(f"played {move['name']}", flush=True)
    return True


async def run(lamp: Lamp, moves: dict[str, dict], *, stay: bool = True) -> None:
    last = float("-inf")
    order = itertools.cycle(moves.values())

    async def next_move(event: dict | None = None) -> None:
        nonlocal last
        if time.monotonic() - last < EVERY_S:
            return
        last = time.monotonic()
        await play(lamp, next(order))

    for name, handler, kwargs, grant in (
        ("person.arrived", next_move, {}, "look"),
        ("touch", next_move, {}, "body"),
        ("phrase.heard", next_move, {"phrases": [PHRASE]}, "hear"),
    ):
        try:
            await lamp.on(name, handler, **kwargs)
        except LampError as refused:  # no_grant: said once, the other triggers still work
            print(f"{name} is not watched ({refused}); make a new code with scripts/lamp.sh pair --grants including {grant} and pair again", flush=True)
    if stay:
        await lamp.wait_closed()


def folder_from(args: list[str]) -> pathlib.Path:
    return pathlib.Path(args[args.index("--moves") + 1]) if "--moves" in args else HERE / "moves"


async def main(args: list[str]) -> None:
    moves = load(folder_from(args))
    if "--list" in args:
        print("\n".join(f"{name}: {len(m['frames']) - 1} steps of {m['step_ms']} ms" for name, m in moves.items()) or "no moves found")
        return
    if not moves:
        sys.exit(f"no moves in {folder_from(args)}: keep one in Lamp School first (scripts/lamp-school.sh)")
    async with await Lamp.connect() as lamp:
        if "--play" in args:
            wanted = args[args.index("--play") + 1]
            if wanted not in moves:
                sys.exit(f"no move called {wanted}: it has {', '.join(moves)}")
            await play(lamp, moves[wanted])
            return
        print(f"{len(moves)} move(s): {', '.join(moves)}. Arrival, a tap or pet, or say \"{PHRASE}\".", flush=True)
        await run(lamp, moves, stay="--once" not in args)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))

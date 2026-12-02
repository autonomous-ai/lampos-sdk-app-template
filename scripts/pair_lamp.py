"""Pair this computer with a lamp, real or virtual. The code and pin are asked at hidden prompts and go
straight to the SDK: never in a command line, a file, a log or the screen.

  .venv/bin/python scripts/pair_lamp.py                       # asks for the lamp's name or address
  .venv/bin/python scripts/pair_lamp.py lamp-75c9.local       # a real lamp
  .venv/bin/python scripts/pair_lamp.py 127.0.0.1 7751        # a virtual lamp (the door port it printed)

Where it is kept: LAMPOS_HOME (a folder of its own per lamp; the one line that differs between lamps).
"""

import asyncio
import getpass
import sys

from lampos import Lamp
from lampos.errors import LampError


def ask(what: str, secret: bool = False) -> str:
    return (getpass.getpass(f"{what}: ") if secret else input(f"{what}: ")).strip()


async def main(argv: list[str]) -> int:
    host = argv[0] if argv else ask("The lamp's name or address (lamp-xxxx.local, or 127.0.0.1 for a virtual lamp)")
    port = int(argv[1]) if len(argv) > 1 else 7731
    name = ask("A name for this computer in the app [my-app]") or "my-app"
    code = ask("The 8-digit code (hidden)", secret=True).replace(" ", "")
    pin = ask("The pin, 64 hex (hidden)", secret=True)
    try:
        pairing = await Lamp.pair(code, host, pin=pin, port=port, name=name)
    except (LampError, OSError, ValueError) as refused:
        # The message never holds the code or the pin.
        message = str(refused)
        for secret in (code, pin):
            if secret:  # an empty one would star every character
                message = message.replace(secret, "********")
        print(f"not paired: {message}", file=sys.stderr)
        print("A code lives 5 minutes and works once: get a new one in the app, and check the name or address.", file=sys.stderr)
        return 1
    print(f"paired with {pairing.lamp} as {pairing.client}: {', '.join(pairing.grants)}")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))

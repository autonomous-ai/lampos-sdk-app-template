"""Thinking in your own program: this app asks a model on the team's relay key, then drives the lamp with the answer.

OpenClaw is the lamp's brain in this template. This is the safety net when OpenClaw is not there (yet): YOUR program does the
thinking. When a person walks in, it asks the model for a one-line greeting and the lamp says it. Change `greeting()` (or add
your own `think()` calls) and you have another app.

  .venv/bin/python app/think.py            # against the lamp this computer is paired with (LAMPOS_HOME)
  .venv/bin/python app/think.py --once     # do one greeting now, then exit (no need to wait for a person)

The relay key is the team's one key, kept in a file only you can read (docs/relay-key.md: `tools/virtual-lamp-docker.sh keys set relay`, run in .vendor/lampOS/lampOS). This program
reads it from that file, sends it only to the relay (https, as the lamp's own voice does), and never prints it or puts it in a
log, a command line or an exception.
"""

import asyncio
import json
import os
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from lampos import Lamp
from lampos.errors import LampError

GREET_EVERY_S = 60  # a lamp that talks at every face reads as a machine
ASK_TIMEOUT_S = 20
MOST_WORDS = 14

# The company relay, as the lamp's own voice reaches it (lampOS crates/sim real_voice.rs RELAY_URL, deploy/product/settings/second.json).
# The relay serves DeepSeek at <base>/v1/deepseek, OpenAI-compatible: POST <that>/chat/completions with the key as a bearer token.
RELAY_URL = "https://campaign-api.autonomous.ai/api/v1/ai"
MODEL = "deepseek-flash"  # the voice's text model (crates/voice second_config.rs DEEPSEEK_MODEL), asked with thinking off

# Where the key file may be, first one that exists wins: the one the virtual lamp's launchers use, the one `keys set relay` uses on
# Linux, and a one-line file holding just the key.
KEYS_FILES = (
    os.environ.get("LAMPOS_VOICE_KEYS_FILE", ""),
    str(Path.home() / ".lampos-virtual" / "keys" / "voice-keys.toml"),
    str(Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "lampos" / "voice-keys.toml"),
    str(Path.home() / ".lampos-virtual" / "keys" / "relay"),
)


class NoRelay(Exception):
    """The relay key is missing or unusable; the message says what to do and never holds the key."""


@dataclass(frozen=True)
class Relay:
    key: str
    chat_url: str

    def __repr__(self) -> str:  # a Relay in a traceback or a log must not show the key
        return f"Relay(chat_url={self.chat_url!r}, key=<hidden>)"


def chat_url(base: str) -> str:
    """The relay's DeepSeek chat address for `base` (as lamp-sim derives it: `.../ai` gives `.../ai/v1/deepseek`)."""
    base = base.rstrip("/")
    deepseek = f"{base}/v1/deepseek" if base.endswith("/ai") else f"{base}/deepseek"
    return f"{deepseek}/chat/completions"


def _https_with_host(url: str) -> bool:
    parts = urlsplit(url)
    return parts.scheme == "https" and bool(parts.hostname) and not (parts.query or parts.fragment or parts.username or parts.password)


def _read_relay_table(text: str) -> dict:
    """The `[relay]` table (`key`, `url`) of a voice-keys.toml, without needing Python 3.11's tomllib."""
    try:
        import tomllib

        return tomllib.loads(text).get("relay", {})
    except ImportError:
        pass
    table, inside = {}, False
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if line.startswith("["):
            inside = line == "[relay]"
        elif inside and "=" in line:
            name, _, value = line.partition("=")
            table[name.strip()] = value.strip().strip('"')
    return table


def load_relay(paths=None) -> Relay:
    """The team's relay key and address from the key file (never printed). Raises NoRelay saying what to do."""
    for path in (paths if paths is not None else KEYS_FILES):
        if not path or not Path(path).is_file():
            continue
        text = Path(path).read_text().strip()
        if Path(path).suffix == ".toml":
            table = _read_relay_table(text)
            key, base = str(table.get("key", "")).strip(), str(table.get("url", "")).strip() or RELAY_URL
        else:  # a file with just the key on one line
            key, base = text.splitlines()[0].strip() if text else "", RELAY_URL
        if not key:
            continue
        if not _https_with_host(base):
            raise NoRelay("the relay address in the key file must be an https:// address with a host and no ? # or @ (your key is sent there)")
        return Relay(key=key, chat_url=chat_url(base))
    raise NoRelay("no relay key found: set it with  tools/virtual-lamp-docker.sh keys set relay  (in .vendor/lampOS/lampOS; docs/relay-key.md); it is kept in ~/.lampos-virtual/keys")


def ask(relay: Relay, system: str, user: str) -> str:
    """One question to the model through the relay: the answer's text. Blocking: call it with asyncio.to_thread."""
    body = {
        "model": MODEL,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "stream": False,
        "thinking": {"type": "disabled"},  # an answer now, not a long think
        "max_tokens": 80,
    }
    request = urllib.request.Request(
        relay.chat_url,
        data=json.dumps(body).encode(),
        # A User-Agent of our own: the relay's edge refuses Python's default one (403, "error code: 1010").
        headers={"Authorization": f"Bearer {relay.key}", "Content-Type": "application/json", "User-Agent": "lampos-app-template/think"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=ASK_TIMEOUT_S) as answer:
            reply = json.load(answer)
    except urllib.error.HTTPError as refused:  # 401/403: the key; 429: too many
        raise RuntimeError(f"the relay answered {refused.code}") from None  # `from None`: no request (and its header) in the trace
    except (urllib.error.URLError, TimeoutError, OSError) as down:
        raise RuntimeError(f"the relay is not reachable ({type(down).__name__})") from None
    try:
        return reply["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, AttributeError):
        raise RuntimeError("the relay's answer had no text") from None


def one_line(text: str) -> str:
    """What the lamp says: one short line, no quotes, no markup."""
    line = " ".join(text.replace("*", "").replace("`", "").split()).strip("\"'“”")
    words = line.split()
    return " ".join(words[:MOST_WORDS]).rstrip(",;:") if len(words) > MOST_WORDS else line


def part_of_day(hour: int) -> str:
    return "morning" if 5 <= hour < 12 else "afternoon" if 12 <= hour < 18 else "evening" if 18 <= hour < 22 else "night"


def greeting(relay: Relay, hour: int) -> str:
    """Ask the model for one warm hello for this time of day. Change the prompt: this is where your app thinks."""
    system = (
        "You are a small desk lamp with a kind, calm voice. Answer with ONE short sentence of at most 12 words, "
        "no emoji, no quotes, nothing else."
    )
    user = f"Someone just walked into the room. It is {part_of_day(hour)}. Say a warm hello."
    return one_line(ask(relay, system, user))


async def politely(what: str, call):
    """One lamp call; a refusal (no_grant, rate, busy, private...) is normal: say so and carry on."""
    try:
        answer = await call
        print(f"ok: {what}", flush=True)
        return answer
    except LampError as refused:
        print(f"not now ({what}): {refused}", flush=True)
        return None


async def welcome(lamp: Lamp, relay: Relay, hour: int) -> None:
    """The lamp notices, thinks, and says the model's line. The light and the nod come at once; the thinking takes a second or two."""
    await politely("light", lamp.light("warm", 3, 3000))  # the lamp noticed: at once, not after the model
    try:
        line = await asyncio.to_thread(greeting, relay, hour)  # off the event loop: the lamp keeps answering meanwhile
    except RuntimeError as trouble:
        print(f"no greeting: {trouble}", flush=True)  # the lamp stays quiet rather than say a canned line as if it thought
        return
    print(f"model: {line}", flush=True)
    await politely("say", lamp.say(line, wait=True))
    await politely("gesture", lamp.gesture("nod"))


async def run(lamp: Lamp, relay: Relay, *, stay: bool = True, now=time.localtime) -> None:
    if not stay:
        await welcome(lamp, relay, now().tm_hour)
        return
    last = float("-inf")

    async def arrived(event: dict) -> None:
        nonlocal last
        if time.monotonic() - last < GREET_EVERY_S:
            return
        last = time.monotonic()
        await welcome(lamp, relay, now().tm_hour)

    await lamp.on("person.arrived", arrived)  # needs the `look` grant
    print("waiting for a person to arrive; Ctrl-C to stop", flush=True)
    await lamp.wait_closed()


async def main() -> None:
    try:
        relay = load_relay()
    except NoRelay as why:
        sys.exit(f"think.py: {why}")
    async with await Lamp.connect() as lamp:
        await run(lamp, relay, stay="--once" not in sys.argv)


if __name__ == "__main__":
    asyncio.run(main())

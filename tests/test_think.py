"""app/think.py on lampos's fake lamp and a fake relay on this computer (no hardware, no network, no real key).  .venv/bin/pytest"""

import asyncio
import importlib.util
import json
import pathlib
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from lampos.testing import FakeLamp

spec = importlib.util.spec_from_file_location("think", pathlib.Path(__file__).parent.parent / "app/think.py")
think = importlib.util.module_from_spec(spec)
spec.loader.exec_module(think)

KEY = "test-not-real-relay-key-think"


class FakeRelay:
    """A relay on 127.0.0.1 that answers the OpenAI-compatible chat the way the real one does, and notes what it was asked."""

    def __init__(self, answer="Good evening, welcome in.", status=200):
        self.asked, self.answer, self.status = [], answer, status
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                outer.asked.append({"path": self.path, "auth": self.headers.get("Authorization"), "ua": self.headers.get("User-Agent"), "body": body})
                self.send_response(outer.status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                reply = {"choices": [{"index": 0, "message": {"role": "assistant", "content": outer.answer}}]}
                self.wfile.write(json.dumps(reply if outer.status == 200 else {"error": "no"}).encode())

            def log_message(self, *_):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}/ai/v1/deepseek/chat/completions"

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_):
        self.server.shutdown()
        self.server.server_close()

    def relay(self):
        return think.Relay(key=KEY, chat_url=self.url)


def test_the_relays_chat_address_is_the_one_the_lamps_voice_uses():
    assert think.chat_url("https://campaign-api.autonomous.ai/api/v1/ai") == "https://campaign-api.autonomous.ai/api/v1/ai/v1/deepseek/chat/completions"
    assert think.chat_url("https://relay.example.invalid/team/") == "https://relay.example.invalid/team/deepseek/chat/completions"


def test_the_key_comes_from_the_key_file_and_is_never_shown(tmp_path, capsys):
    keys = tmp_path / "voice-keys.toml"
    keys.write_text(f'[relay]\nkey = "{KEY}"\n')
    relay = think.load_relay([str(keys)])
    assert relay.key == KEY and relay.chat_url.startswith("https://campaign-api.autonomous.ai/")
    assert KEY not in repr(relay) and KEY not in str(relay)
    one_line_file = tmp_path / "relay"
    one_line_file.write_text(KEY + "\n")
    assert think.load_relay([str(tmp_path / "missing"), str(one_line_file)]).key == KEY
    assert capsys.readouterr().out == ""


def test_a_missing_key_says_what_to_do_and_a_relay_url_must_be_https(tmp_path):
    with pytest.raises(think.NoRelay, match="virtual-lamp-docker.sh keys set relay"):
        think.load_relay([str(tmp_path / "nothing.toml")])
    keys = tmp_path / "voice-keys.toml"
    keys.write_text(f'[relay]\nkey = "{KEY}"\nurl = "http://relay.example.invalid/ai"\n')
    with pytest.raises(think.NoRelay) as refused:
        think.load_relay([str(keys)])
    assert KEY not in str(refused.value)  # the key is sent only to https, and the message does not hold it


def test_the_question_goes_to_the_chat_with_the_key_as_a_bearer_and_thinking_off():
    with FakeRelay("Good evening, welcome in.") as fake:
        line = think.greeting(fake.relay(), 20)
    assert line == "Good evening, welcome in."
    asked = fake.asked[0]
    assert asked["path"] == "/ai/v1/deepseek/chat/completions"
    assert asked["auth"] == f"Bearer {KEY}"
    assert asked["ua"] and "urllib" not in asked["ua"].lower()  # the relay's edge refuses Python's default (403, 1010)
    assert asked["body"]["model"] == "deepseek-flash" and asked["body"]["thinking"] == {"type": "disabled"} and asked["body"]["stream"] is False
    assert "evening" in asked["body"]["messages"][1]["content"]


def test_a_refused_key_is_an_error_without_the_key(capsys):
    with FakeRelay(status=403) as fake:
        with pytest.raises(RuntimeError) as why:
            think.greeting(fake.relay(), 9)
    assert "403" in str(why.value) and KEY not in str(why.value) and KEY not in repr(why.value.__cause__)


def test_what_the_lamp_says_is_one_short_clean_line():
    assert think.one_line('  "Hello **there**,\n welcome in."  ') == "Hello there, welcome in."
    assert len(think.one_line("word " * 40).split()) == think.MOST_WORDS


def test_a_person_arrives_the_lamp_lights_thinks_says_the_line_and_nods(capsys):
    async def go():
        with FakeRelay("Good evening, welcome in.") as fake:
            async with FakeLamp(grants="all") as lamp_side:
                lamp = await lamp_side.connect()
                await think.run(lamp, fake.relay(), stay=False, now=lambda: type("T", (), {"tm_hour": 20})())
                return lamp_side

    fake_lamp = asyncio.run(go())
    assert fake_lamp.asked("light")[0]["colour"] == "warm"
    assert fake_lamp.asked("say")[0]["text"] == "Good evening, welcome in."
    assert [g["name"] for g in fake_lamp.asked("gesture")] == ["nod"]
    assert KEY not in capsys.readouterr().out


def test_when_the_relay_is_down_the_lamp_stays_quiet_and_says_why(capsys):
    async def go():
        with FakeRelay(status=500) as fake:
            relay = fake.relay()
        async with FakeLamp(grants="all") as lamp_side:  # the fake relay is stopped: nothing answers
            lamp = await lamp_side.connect()
            await think.run(lamp, relay, stay=False)
            return lamp_side

    fake_lamp = asyncio.run(go())
    assert fake_lamp.asked("say") == []
    out = capsys.readouterr().out
    assert "no greeting: the relay is not reachable" in out and KEY not in out


def test_the_app_greets_a_person_once_a_minute_at_most():
    async def go():
        with FakeRelay("Hello, welcome in.") as fake:
            async with FakeLamp(grants="all") as lamp_side:
                lamp = await lamp_side.connect()
                task = asyncio.create_task(think.run(lamp, fake.relay(), stay=True))
                await asyncio.sleep(0.2)
                await lamp_side.emit("person.arrived", count=1, near=0.5)
                await asyncio.sleep(0.8)
                await lamp_side.emit("person.arrived", count=1, near=0.5)  # a second face within the minute
                await asyncio.sleep(0.5)
                task.cancel()
                return lamp_side, len(fake.asked)

    fake_lamp, asks = asyncio.run(go())
    assert len(fake_lamp.asked("say")) == 1 and asks == 1

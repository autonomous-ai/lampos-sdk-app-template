"""The notes-taker (examples/notes-taker) on lampos's fake lamp."""

import asyncio
import importlib.util
import pathlib

import pytest
from lampos import Lamp
from lampos.testing import FakeLamp

spec = importlib.util.spec_from_file_location("nt", pathlib.Path(__file__).parent.parent / "examples/notes-taker/notes_taker.py")
nt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nt)


def test_the_brief_is_plain_text_from_the_events():
    async def go():
        async with FakeLamp(grants="all") as fake:
            lamp = await fake.connect()
            window = asyncio.create_task(nt.gather(lamp, 0.6))
            await asyncio.sleep(0.2)
            await fake.emit("person.arrived", count=1, near=0.5)
            await fake.emit("sound.heard", **{"class": "knock", "score": 0.8})
            await fake.emit("person.left")
            ctx = await window
            return ctx.brief()

    brief = asyncio.run(go())
    assert "someone arrived" in brief and "a sound: knock" in brief and "the person left" in brief
    assert brief.startswith("Time: ") and len(nt.ASK + brief) <= nt.TASK_MAX


def test_a_missing_grant_is_named_not_fatal(capsys):
    async def go():
        async with FakeLamp(grants=("light",)) as fake:  # no look, hear, sound, air, speech
            lamp = await fake.connect()
            ctx = await nt.gather(lamp, 0.1)
            return ctx.brief()

    brief = asyncio.run(go())
    assert "Not told, no grant" in brief and "person.arrived" in brief


def test_a_long_window_is_cut_to_the_task_size():
    ctx = nt.Context()
    for i in range(400):
        ctx.add(f"a sound: knock {i}")
    brief = ctx.brief()
    assert len(nt.ASK + brief) <= nt.TASK_MAX and "older lines cut" in brief and "knock 399" in brief


def test_without_agent_task_the_brief_is_printed_and_nothing_is_sent(capsys):
    class Old:  # an SDK without agent_task (the pinned one)
        pass

    sent = asyncio.run(nt.hand_to_brain(Old(), "Time: now\nNothing happened."))
    assert sent is False and "agent.task is not in this SDK yet" in capsys.readouterr().out


@pytest.mark.skipif(not hasattr(Lamp, "agent_task"), reason="an SDK with agent.task (lampOS lamp-voice, #9130) is needed")
def test_the_brief_goes_to_the_brain_and_the_end_is_printed(capsys):
    async def go():
        async with FakeLamp(grants="all") as fake:
            lamp = await fake.connect()
            ok = await nt.hand_to_brain(lamp, "Time: now\nsomeone arrived", wait_s=5)
            return ok, fake.asked("agent.task")

    ok, asked = asyncio.run(go())
    out = capsys.readouterr().out
    assert ok and asked and asked[0]["text"].startswith(nt.ASK) and "someone arrived" in asked[0]["text"]
    assert "started on openclaw" in out and "finished" in out

"""Smoke test: the Python app against lampos's fake lamp (no hardware, no pairing).  .venv/bin/pytest"""

import asyncio
import importlib.util
import pathlib

import pytest

from lampos import Lamp
from lampos.testing import FakeLamp

spec = importlib.util.spec_from_file_location("app", pathlib.Path(__file__).parent.parent / "examples/lamp-only/python/app.py")
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def test_app_drives_the_fake_lamp():
    async def go():
        async with FakeLamp(grants="all") as fake:
            lamp = await fake.connect()
            await app.run(lamp, stay=False)
            assert fake.asked("say")[0]["text"].startswith("Hello")
            assert fake.asked("gesture")[0]["name"] == "greeting"
            assert fake.asked("light")[0]["colour"] == "warm"
            assert len(fake.asked("look")) == 2
            await fake.emit("person.facing", facing=True)
            await asyncio.sleep(0.2)
            assert [g["name"] for g in fake.asked("gesture")] == ["greeting", "nod"]

    asyncio.run(go())


def test_a_refusal_is_handled_not_raised(capsys):
    async def go():
        async with FakeLamp(grants="all") as fake:
            fake.refuse_next("say", "private", "the lamp is private")
            lamp = await fake.connect()
            await app.run(lamp, stay=False)
            assert fake.asked("gesture")  # carried on after the refusal

    asyncio.run(go())
    assert "not now (say)" in capsys.readouterr().out


def test_the_watcher_greets_once_and_says_what_is_coming(capsys):
    watcher = importlib.util.module_from_spec(
        spec2 := importlib.util.spec_from_file_location("watcher", pathlib.Path(__file__).parent.parent / "app/watcher.py")
    )
    spec2.loader.exec_module(watcher)

    async def go():
        async with FakeLamp(grants="all") as fake:
            lamp = await fake.connect()
            await watcher.run(lamp, stay=False)
            await fake.emit("person.arrived", count=1, near=0.4)
            await fake.emit("person.arrived", count=1, near=0.4)  # a second one inside a minute is not greeted
            await asyncio.sleep(0.3)
            assert [g["name"] for g in fake.asked("gesture")] == ["greeting"]

    asyncio.run(go())
    out = capsys.readouterr().out
    assert ("handed to OpenClaw" in out) if hasattr(Lamp, "agent_task") else ("not in this SDK yet" in out)  # the real call on an SDK with #9130


@pytest.mark.skipif(not hasattr(Lamp, "agent_task"), reason="an SDK with agent.task is needed")
def test_without_the_agent_grant_the_watcher_says_what_it_would_ask(capsys):
    watcher = importlib.util.module_from_spec(
        spec2 := importlib.util.spec_from_file_location("watcher", pathlib.Path(__file__).parent.parent / "app/watcher.py")
    )
    spec2.loader.exec_module(watcher)

    async def go():
        async with FakeLamp(grants=("look", "body")) as fake:  # no `agent`
            lamp = await fake.connect()
            await watcher.run(lamp, stay=False)
            await fake.emit("person.arrived", count=1, near=0.4)
            await asyncio.sleep(0.3)

    asyncio.run(go())
    out = capsys.readouterr().out
    assert "would ask OpenClaw: 'Someone just arrived." in out and "--grants ...,agent" in out


def test_the_watcher_once_waits_for_one_arrival_then_says_done(capsys):
    watcher = importlib.util.module_from_spec(
        spec2 := importlib.util.spec_from_file_location("watcher", pathlib.Path(__file__).parent.parent / "app/watcher.py")
    )
    spec2.loader.exec_module(watcher)

    async def go():
        async with FakeLamp(grants="all") as fake:
            lamp = await fake.connect()
            job = asyncio.create_task(watcher.run(lamp, once=True))
            await asyncio.sleep(0.2)
            assert not job.done()  # it waits
            await fake.emit("person.arrived", count=1, near=0.4)
            await asyncio.wait_for(job, 5)

    asyncio.run(go())
    out = capsys.readouterr().out
    assert "done: one arrival handled" in out and "closed" not in out

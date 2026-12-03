"""The lamp-learn example (examples/lamp-learn, a public app, Apache-2.0): one lesson item on the fake lamp, and the
Store package it builds passes `lamp app check` and pushes to a fake lamp. Its own 80 tests (voice, MCP, fuzz; about 4
minutes) run in its folder: `cd examples/lamp-learn && pip install -e '.[test]' && pytest`."""

import asyncio
import importlib.util
import pathlib
import sys

import pytest

from lampos.app import check
from lampos.testing import FakeLamp

HERE = pathlib.Path(__file__).parent.parent / "examples/lamp-learn"
pytestmark = pytest.mark.skipif(sys.version_info < (3, 11), reason="lamp-learn needs Python 3.11 or newer")
sys.path.insert(0, str(HERE / "src"))

from lamp_learn import Progress, Session, parse  # noqa: E402


def build_package(out):
    spec = importlib.util.spec_from_file_location("lamp_learn_build", HERE / "app/build_package.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.build(14072, out)


def test_the_store_package_passes_the_apps_own_check(tmp_path):
    tar = build_package(tmp_path)
    report = check(tar)
    assert not report.errors, report.errors


def test_a_drill_item_is_right_when_the_phrase_is_heard(tmp_path):
    lesson = parse({"id": "t", "title": "Tiny", "target": "en",
                    "items": [{"id": "a", "kind": "repeat", "phrase": "good morning", "accept": ["morning everyone"]}]})

    async def go():
        async with FakeLamp(grants="all") as fake:
            lamp = await fake.connect()
            session = await Session.open(lamp, lesson, listen_s=1.0, progress=Progress(tmp_path / "p.json"), language="en")

            async def learner():
                await asyncio.sleep(0.2)
                await fake.emit("phrase.heard", phrase="morning everyone")

            task = asyncio.ensure_future(learner())
            result = await session.run_item(lesson.item("a"))
            await task
            assert result.right is True and result.tries == 1
            assert fake.asked("say")[0] == {"text": "Say after me: good morning"}
            await lamp.close()

    asyncio.run(go())


def test_the_package_pushes_to_a_fake_lamp_and_is_listed(tmp_path):
    tar = build_package(tmp_path)

    async def go():
        async with FakeLamp(grants="all") as fake:
            lamp = await fake.connect()
            app = await lamp.push_app(tar)
            assert app["name"] == "lamp-learn" and app["from"] == "computer"
            assert [a["name"] for a in await lamp.apps()] == ["lamp-learn"]
            await lamp.remove_app("lamp-learn")
            assert await lamp.apps() == []

    asyncio.run(go())

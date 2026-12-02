"""The greeter app (examples/ship-an-app): runs as an installed app on the fake lamp's app socket, checks, packs, and
pushes to a fake lamp.  .venv/bin/pytest tests/test_ship_an_app.py"""

import asyncio
import importlib.util
import pathlib
import tarfile
import io

from lampos import Lamp
from lampos.app import check, pack
from lampos.testing import FakeLamp

APP = pathlib.Path(__file__).parent.parent / "examples/ship-an-app/greeter"
spec = importlib.util.spec_from_file_location("greeter_app", APP / "src/greeter/app.py")
greeter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(greeter)


def test_the_folder_checks_ok_and_packs_unsigned():
    report = check(APP)
    assert not report.errors, report.errors
    package = pack(APP)
    assert package.name == "greeter"
    names = tarfile.open(fileobj=io.BytesIO(package.data)).getnames()
    assert "lamp-skill.json" in names and "greeter/src/greeter/app.py" in names
    assert "lamp-skill.sig" not in names  # the Store signs it at approval; a developer never does


def test_the_greeter_nods_as_an_installed_app():
    async def go():
        async with FakeLamp(app=True, app_name="greeter", app_grants=("body", "light", "look")) as fake:
            async with await Lamp.connect_app(path=fake.app_path) as lamp:
                assert lamp.app == "greeter"
                await greeter.run(lamp, stay=False)
                await fake.emit("person.arrived", count=1, near=0.4)
                await fake.emit("person.arrived", count=1, near=0.4)  # a second one inside a minute is not greeted
                await asyncio.sleep(0.3)
                assert [g["name"] for g in fake.asked("gesture")] == ["greeting"]
                assert fake.asked("light")[0]["colour"] == "warm"

    asyncio.run(go())


def test_the_greeter_pushes_to_a_fake_lamp():
    async def go():
        async with FakeLamp(grants="all") as fake:
            lamp = await fake.connect()
            app = await lamp.push_app(APP)
            assert app["name"] == "greeter" and app["from"] == "computer"
            assert [a["name"] for a in await lamp.apps()] == ["greeter"]
            await lamp.remove_app("greeter")
            assert await lamp.apps() == []

    asyncio.run(go())

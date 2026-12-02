"""scripts/pair_lamp.py and scripts/check_lamp.py against the fake lamp: pairing asks at hidden prompts, never in a command line."""

import asyncio
import importlib.util
import pathlib

from lampos.testing import FakeLamp


def load(name):
    spec = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).parent.parent / f"scripts/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_pair_lamp_pairs_from_hidden_prompts_and_shows_neither_code_nor_pin(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("LAMPOS_HOME", str(tmp_path / "home"))
    pair_lamp = load("pair_lamp")

    async def go():
        async with FakeLamp(grants=("body", "light", "agent")) as fake:
            monkeypatch.setattr("builtins.input", lambda _prompt="": "my-app")
            monkeypatch.setattr("getpass.getpass", lambda _prompt="": fake.code if "code" in _prompt else fake.pin)
            status = await pair_lamp.main([fake.host, str(fake.port)])
            return status, fake.code, fake.pin

    status, code, pin = asyncio.run(go())
    out = capsys.readouterr()
    assert status == 0 and "paired with" in out.out
    assert code not in out.out + out.err and pin not in out.out + out.err


def test_pair_lamp_says_a_wrong_code_without_printing_it(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("LAMPOS_HOME", str(tmp_path / "home"))
    pair_lamp = load("pair_lamp")

    async def go():
        async with FakeLamp(grants=("body",)) as fake:
            monkeypatch.setattr("builtins.input", lambda _prompt="": "my-app")
            monkeypatch.setattr("getpass.getpass", lambda _prompt="": "00000000" if "code" in _prompt else fake.pin)
            return await pair_lamp.main([fake.host, str(fake.port)]), fake.pin

    status, pin = asyncio.run(go())
    out = capsys.readouterr()
    assert status == 1 and "not paired" in out.err and "00000000" not in out.err and pin not in out.err


def test_pair_lamp_with_an_empty_code_and_pin_does_not_star_every_character(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("LAMPOS_HOME", str(tmp_path / "home"))
    pair_lamp = load("pair_lamp")

    async def go():
        async with FakeLamp(grants=("body",)) as fake:
            monkeypatch.setattr("builtins.input", lambda _prompt="": "my-app")
            monkeypatch.setattr("getpass.getpass", lambda _prompt="": "")
            return await pair_lamp.main([fake.host, str(fake.port)])

    assert asyncio.run(go()) == 1
    assert "*********" not in capsys.readouterr().err.replace("********", "", 1)

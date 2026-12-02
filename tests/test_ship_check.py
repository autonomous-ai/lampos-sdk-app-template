"""scripts/ship_check.py against the fake lamp: the whole path passes, and the stops say what to do."""

import asyncio
import importlib.util
import pathlib

from lampos.testing import FakeLamp

spec = importlib.util.spec_from_file_location("ship_check", pathlib.Path(__file__).parent.parent / "scripts/ship_check.py")
ship_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ship_check)


def run(grants, virtual=False):
    async def go():
        async with FakeLamp(grants=grants) as fake:
            real = await fake.connect()
            async with FakeLamp(grants="all") as other:
                rows = await ship_check.run_checks(real, await other.connect() if virtual else None, gap=0, wait_s=3)
            if "skills" in real.grants:
                assert await real.apps() == []  # nothing left on the lamp
            return rows

    return asyncio.run(go())


def test_the_whole_path_passes_with_the_greeter_on_a_virtual_lamp():
    rows = run(("body", "light", "look", "skills"), virtual=True)
    assert [(r.step, r.result) for r in rows] == [
        ("hello", "PASS"), ("greeter", "PASS"), ("check", "PASS"), ("pack", "PASS"), ("push", "PASS"),
        ("list", "PASS"), ("update", "PASS"), ("remove", "PASS"), ("no-grant", "PASS")]


def test_without_a_virtual_lamp_the_greeter_step_is_skipped_not_failed():
    rows = run(("body", "light", "look", "skills"))
    assert {r.step: r.result for r in rows}["greeter"] == "SKIP"
    assert ship_check.summary(rows) == 0


def test_a_pairing_without_skills_stops_at_hello_and_says_what_to_tick():
    rows = run(("body", "light", "look"))
    assert [(r.step, r.result) for r in rows] == [("hello", "FAIL")]
    assert "lacks `skills`" in rows[0].note and "pair again" in rows[0].note
    assert ship_check.summary(rows) == 1

"""The Lamp School player (examples/lamp-school) on lampos's fake lamp."""

import asyncio
import importlib.util
import json
import pathlib

from lampos.testing import FakeLamp

root = pathlib.Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("pm", root / "examples/lamp-school/play_moves.py")
pm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pm)


def test_the_sample_moves_pass_the_lamps_own_check():
    moves = pm.load(root / "examples/lamp-school/moves")
    assert set(moves) == {"big_idea", "peekaboo", "champion"}


def test_a_move_the_body_would_refuse_is_said_and_left_out(tmp_path, capsys):
    (tmp_path / "bad.json").write_text(json.dumps({"name": "bad", "step_ms": 40, "frames": [[0] * 5, [9000, 0, 0, 0, 0]]}))
    (tmp_path / "junk.json").write_text("not json")
    assert pm.load(tmp_path) == {}
    said = capsys.readouterr().out
    assert "bad.json: the lamp would refuse it" in said and "junk.json: not a move file" in said


def test_a_move_reaches_the_lamp_with_its_own_frames():
    moves = pm.load(root / "examples/lamp-school/moves")

    async def go():
        async with FakeLamp(grants=("body",)) as fake:
            lamp = await fake.connect()
            ok = await pm.play(lamp, moves["big_idea"])
            return ok, fake.asked("move")

    ok, asked = asyncio.run(go())
    assert ok and len(asked) == 1
    assert asked[0]["frames"] == moves["big_idea"]["frames"] and asked[0]["step_ms"] == moves["big_idea"]["step_ms"]


def test_an_arrival_plays_one_move_and_a_second_within_a_minute_does_not():
    moves = pm.load(root / "examples/lamp-school/moves")

    async def go():
        async with FakeLamp(grants="all") as fake:
            lamp = await fake.connect()
            await pm.run(lamp, moves, stay=False)
            await fake.emit("person.arrived", count=1, near=0.5)
            await asyncio.sleep(0.5)
            await fake.emit("person.arrived", count=1, near=0.5)
            await asyncio.sleep(0.3)
            return fake.asked("move")

    assert len(asyncio.run(go())) == 1

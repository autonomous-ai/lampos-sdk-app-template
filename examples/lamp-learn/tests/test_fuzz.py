"""Fuzz tests: random (seeded) inputs through what the learner's voice and
the progress file reach, checked against the lamp's rules."""

from __future__ import annotations

import itertools
import json
import random
import re

import pytest

from lamp_learn import lesson as lessons
from lamp_learn.coach import Session
from lamp_learn.listen import GROUPS, LIST_LESSONS, WAKE, _sentences, choose, menu, wake_phrases
from lamp_learn.progress import Progress

LEVELS = ("A1", "A2", "B1", "B2", "C1", "C2")
SEED = 7415
# The lamp's rules for phrases (lamp-control): at most 16 a connection, each
# at least 8 letters and at most 64 characters.
MOST = 16


def _ok_phrase(p: str) -> bool:
    return len(re.findall(r"[a-z]", p)) >= 8 and len(p) <= 64 and p == p.lower().strip()


def _level_sets():
    yield None
    for n in range(1, len(LEVELS) + 1):
        yield from itertools.combinations(LEVELS, n)


def _random_progress(tmp_path, rnd: random.Random) -> Progress:
    progress = Progress(tmp_path / f"p{rnd.random()}.json")
    every = list(lessons.builtin().values())
    for _ in range(rnd.randint(0, 60)):
        found = rnd.choice(every)
        item = rnd.choice(found.items)
        progress.record(found.id, item.id, rnd.random() < 0.6, now=rnd.uniform(0, 4e9))
    return progress


def test_every_lesson_fits_the_lamps_phrase_rules():
    for found in lessons.builtin().values():
        phrases = Session.phrases_for(found)
        assert len(phrases) <= MOST, found.id
        assert len(set(phrases)) == len(phrases), found.id
        bad = [p for p in phrases if not _ok_phrase(p)]
        assert not bad, (found.id, bad)


def test_wake_and_menu_phrases_fit_for_every_level_choice(tmp_path):
    progress = Progress(tmp_path / "p.json")
    for levels in _level_sets():
        phrases, direct = wake_phrases(levels)
        assert len(phrases) <= MOST and len(set(phrases)) == len(phrases), levels
        assert all(_ok_phrase(p) for p in phrases), (levels, [p for p in phrases if not _ok_phrase(p)])
        for found in direct.values():
            assert levels is None or found.level in levels
        for phrase in LIST_LESSONS:
            line, choices = menu(progress, phrase, levels)
            assert line
            assert len(choices) <= MOST, (levels, phrase)
            bad = [p for p in choices if not _ok_phrase(p)]
            assert not bad, (levels, phrase, bad)


def test_choose_never_breaks_and_keeps_to_the_levels(tmp_path):
    rnd = random.Random(SEED)
    junk = ["", "english", "lesson", "zzz", "start my english lessons", "list", "stop english lesson", "ENGLISH LESSON", "next  english lesson"]
    for _ in range(400):
        levels = rnd.choice(list(_level_sets()))
        progress = _random_progress(tmp_path, rnd)
        # Only what the lamp listens for at these levels can be heard.
        phrase = rnd.choice(wake_phrases(levels)[0] + junk)
        found, due, note = choose(phrase, progress, levels)
        assert isinstance(note, str) and isinstance(due, bool)
        if found is not None and levels is not None:
            assert found.level in levels, (phrase, levels, found.id)


def test_menu_by_level_lists_only_that_levels_lessons(tmp_path):
    rnd = random.Random(SEED + 1)
    for _ in range(100):
        progress = _random_progress(tmp_path, rnd)
        group, levels = rnd.choice(GROUPS)
        line, choices = menu(progress, f"list {group} lessons")
        assert choices, group
        assert all(found.level in levels for found in choices.values()), group
        for name in choices:
            assert name.removesuffix(" lesson").replace(" lesson", "") in line.lower(), (name, line)


@pytest.mark.parametrize("content", [
    "", "{", "null", "[]", '"text"', "42", '{"learners": 5}', '{"learners": {"default": []}}',
    '{"learners": {"default": {"cards": "x"}}}', '{"learners": {"default": {"cards": {"a": 1}}}}',
    '{"learners": {"default": {"cards": {"en-a1-family": {"x": "y"}}}}}', "\x00\xff garbage",
])
def test_a_damaged_progress_file_never_stops_a_lesson(tmp_path, content):
    path = tmp_path / "progress.json"
    path.write_bytes(content.encode("utf-8", "surrogateescape") if isinstance(content, str) else content)
    progress = Progress(path)
    # What listening mode does with it: choose today's lesson and record an answer.
    found, _, _ = choose("start my english lesson", progress, None)
    assert found is not None
    progress.record(found.id, found.items[0].id, True)
    progress.save()
    json.loads(path.read_text())


def test_sentences_keep_every_word_and_drop_none():
    rnd = random.Random(SEED + 2)
    words = ["desk", "family", "food.", "Which", "one?", "Say", "it,", "like", "media.", "lesson!", "a.b", "...", "  "]
    for _ in range(500):
        line = " ".join(rnd.choice(words) for _ in range(rnd.randint(0, 30)))
        parts = _sentences(line)
        assert all(p.strip() for p in parts)
        assert " ".join(parts).split() == line.split()

"""A voice test on a real lamp: this computer plays the learner, out loud.

    lamp-learn listen --levels A1 A2 --log-file /tmp/lamp-learn.log   # in one window
    lamp-learn autotest --log /tmp/lamp-learn.log                     # in another

Put the computer next to the lamp with its sound up. The test speaks each
line with the computer's text-to-speech (macOS `say`; `espeak` elsewhere), and
reads listening mode's log to see what the lamp heard and did. It needs no
connection of its own to the lamp, so listening mode keeps the lamp's phrases.

The scenario (each step passes when its line shows in the log in time):
1. "start family lesson": the family lesson starts by name, and every "say
   after me" is answered right, except one answered wrong on purpose, which
   must be missed; the lesson ends.
2. "list English lessons": the lamp reads the list; "food lesson" picks the
   food lesson.
3. "stop English lesson" during it: the lesson stops.
4. "next English lesson", "repeat English lesson" and "start my English
   lesson": each starts the lesson the learner's progress says (read from
   this computer's progress file), and is stopped by voice at its first item.
   Give `levels` as listening mode has them (A1 A2 by default).

It prints each step with how long the lamp took, and a summary. What it can't
test: a tap or a stroke on the head (no voice for those), and whether the
lamp's own model answered a talk (its words never reach the computer).
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import Callable


def speaker(voice: str | None = None, rate: int = 165) -> Callable[[str], None]:
    """Speak a line out loud and return when it is said."""
    if sys.platform == "darwin" and shutil.which("say"):
        base = ["say", "-r", str(rate)] + (["-v", voice] if voice else [])
    elif shutil.which("espeak"):
        base = ["espeak", "-s", str(rate)]
    else:
        raise RuntimeError("no text-to-speech here: needs macOS `say` or `espeak`")
    return lambda line: subprocess.run(base + [line], check=False)


_STAMP = re.compile(r"^\d\d:\d\d:\d\d\.\d{3} ")


class Log:
    """Listening mode's log, read as it grows."""

    def __init__(self, path: str):
        self.path = path
        self._file = open(path, encoding="utf-8", errors="replace")
        self._file.seek(0, os.SEEK_END)  # only what happens from now on
        self.lines: list[str] = []
        self._pending: list[str] = []  # read but not yet looked at

    def read(self) -> list[str]:
        new = [_STAMP.sub("", line.rstrip("\n")) for line in self._file.readlines()]
        new = [line for line in new if line and not line.startswith("lampos ")]
        self.lines.extend(new)
        self._pending.extend(new)
        return new

    def _next(self) -> str | None:
        if not self._pending:
            self.read()
        return self._pending.pop(0) if self._pending else None

    def wait_for(self, pattern: str, timeout: float, also: Callable[[str], None] | None = None) -> str | None:
        """The first new line matching `pattern` within `timeout` seconds;
        `also` sees every new line on the way."""
        wanted = re.compile(pattern)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            line = self._next()
            if line is None:
                time.sleep(0.2)
                continue
            if also:
                also(line)
            if wanted.search(line):
                return line
        return None


@dataclass
class Step:
    name: str
    ok: bool
    seconds: float
    note: str = ""


@dataclass
class Report:
    steps: list[Step] = field(default_factory=list)

    def add(self, name: str, ok: bool, began: float, note: str = "", out: Callable[[str], None] = print) -> bool:
        step = Step(name, ok, round(time.monotonic() - began, 1), note)
        self.steps.append(step)
        out(f"{'PASS' if ok else 'FAIL'}  {name} ({step.seconds} s){'  ' + note if note else ''}")
        return ok

    @property
    def passed(self) -> int:
        return sum(s.ok for s in self.steps)


# Said instead of the right answer on purpose, to see a miss is a miss.
WRONG = "the weather is nice today"


def run_lesson(log: Log, say: Callable[[str], None], report: Report, *, wrong_at: int = 2, answer_pause: float = 1.5, out=print) -> None:
    """Answer the lesson that just started until it ends: each "listen:" line
    gets its first phrase said, except item `wrong_at` (1-based) gets WRONG."""
    item = 0
    while True:
        began = time.monotonic()
        line = log.wait_for(r"^(listen: |lesson done: )", 90)
        if line is None:
            report.add("lesson goes on", False, began, "no line for 90 s", out)
            return
        if line.startswith("lesson done: "):
            report.add("lesson ends", True, began, line.removeprefix("lesson done: "), out)
            return
        phrases = [p.strip() for p in line.removeprefix("listen: ").split("|")]
        item += 1
        wrong = item == wrong_at
        time.sleep(answer_pause)  # the lamp has just finished "Say after me"
        said = time.monotonic()
        say(WRONG if wrong else phrases[0])
        # "Once more" after a wrong answer is a new listen: the next loop
        # answers it wrong again only if it is the same item, so a missed
        # item stays missed.
        result = log.wait_for(r"^(feedback: |say: Once more|say: Nghe lại|listen: )", 30)
        if wrong:
            while result and not result.startswith("feedback: "):
                if result.startswith("listen: "):
                    time.sleep(answer_pause)
                    say(WRONG)
                result = log.wait_for(r"^(feedback: |listen: )", 30)
            report.add(f"item {item} answered wrong is missed", result == "feedback: missed", said, phrases[0], out)
        else:
            heard_right = result == "feedback: right"
            if not heard_right and result and result.startswith("say: Once more"):
                # Not heard the first time: say it once more, as a learner would.
                line2 = log.wait_for(r"^listen: ", 20)
                if line2:
                    time.sleep(answer_pause)
                    say(phrases[0])
                    heard_right = log.wait_for(r"^feedback: ", 30) == "feedback: right"
                    report.add(f"item {item} heard (second try)", heard_right, said, phrases[0], out)
                    continue
            report.add(f"item {item} heard", heard_right, said, phrases[0], out)


def scenario(
    log_path: str,
    *,
    voice: str | None = None,
    pause: float = 1.5,
    learner: str = "default",
    levels: tuple[str, ...] | None = ("A1", "A2"),
    out=print,
) -> Report:
    log = Log(log_path)
    say = speaker(voice)
    report = Report()

    # 0. Listening mode is up and waiting.
    out("autotest: speaking to the lamp from this computer; keep it next to the lamp, sound up")

    # 1. A lesson by name, answered, with one item wrong on purpose.
    began = time.monotonic()
    say("start family lesson")
    started = log.wait_for(r"^lesson: ", 25)
    if report.add('"start family lesson" starts the family lesson', bool(started and "en-a1-family" in started), began, started or "nothing started", out):
        run_lesson(log, say, report, answer_pause=pause, out=out)
    else:
        log.wait_for(r"^listening: ", 120)

    # 2. The list, then a lesson by name from it.
    log.wait_for(r"^listening: ", 30)
    time.sleep(1)
    began = time.monotonic()
    say("list English lessons")
    listed = log.wait_for(r"^list: ", 25)
    report.add('"list English lessons" reads the list', bool(listed), began, "" if listed else "no list", out)
    if listed:
        # The lamp reads about a dozen short lines, and doesn't hear while it
        # speaks: answer once it says it is waiting.
        log.wait_for(r"^list: said", 120)
        time.sleep(pause)
        began = time.monotonic()
        say("food lesson")
        chosen = log.wait_for(r"^(lesson: |list: nothing chosen)", 40)
        ok = bool(chosen and "en-a1-food" in chosen)
        report.add('"food lesson" picks the food lesson', ok, began, chosen or "nothing", out)

        # 3. Stop it by voice once it is under way.
        if ok:
            log.wait_for(r"^listen: ", 60)
            time.sleep(pause)
            began = time.monotonic()
            say("stop English lesson")
            stopped = log.wait_for(r"^lesson done: ", 40)
            report.add('"stop English lesson" stops it', bool(stopped and "(stopped)" in stopped), began, stopped or "still going", out)

    # 4. Next, repeat and today's lesson: each must start the lesson the
    # learner's progress says, then is stopped by voice at its first item.
    from .listen import choose
    from .progress import Progress

    for phrase in ("next english lesson", "repeat english lesson", "start my english lesson"):
        log.wait_for(r"^listening: ", 60)
        time.sleep(1)
        expected, _, _ = choose(phrase if phrase != "start my english lesson" else "english lesson", Progress(learner=learner), levels)
        began = time.monotonic()
        say(phrase)
        started = log.wait_for(r"^lesson: ", 25)
        ok = bool(started and expected and expected.id in started)
        report.add(f'"{phrase}" starts {expected.id if expected else "nothing"}', ok, began, started or "nothing started", out)
        if started:
            log.wait_for(r"^listen: ", 60)
            time.sleep(pause)
            began = time.monotonic()
            say("stop English lesson")
            stopped = log.wait_for(r"^lesson done: ", 40)
            report.add("  stopped by voice", bool(stopped and "(stopped)" in stopped), began, stopped or "still going", out)

    out(f"autotest: {report.passed} of {len(report.steps)} passed")
    return report


def scenario_levels(log_path: str, *, voice: str | None = None, pause: float = 1.5, pick: int = 1, out=print) -> Report:
    """Every level, through listening mode started with no `--levels`. For
    beginner, intermediate and advanced: "list <level> lessons", choose one by
    name (the `pick`th, 0-based) and answer it all right to its end; then
    "<level> English lesson" must start a lesson at that level, stopped by
    voice at its first item."""
    from . import lesson as lessons
    from .listen import GROUPS, menu
    from .progress import Progress

    log = Log(log_path)
    say = speaker(voice)
    report = Report()
    out("autotest (levels): speaking to the lamp from this computer; keep it next to the lamp, sound up")
    for group, levels in GROUPS:
        _, choices = menu(Progress(), f"list {group} lessons")
        name, lesson = list(choices.items())[min(pick, len(choices) - 1)]
        log.wait_for(r"^listening: ", 90)
        time.sleep(1)
        began = time.monotonic()
        say(f"list {group} lessons")
        listed = log.wait_for(r"^list: ", 25)
        report.add(f'"list {group} lessons" reads them', bool(listed and listed.startswith(f"list: {group.capitalize()} lessons")), began, "" if listed else "no list", out)
        if listed:
            log.wait_for(r"^list: said", 120)
            time.sleep(pause)
            began = time.monotonic()
            say(name)
            chosen = log.wait_for(r"^(lesson: |list: nothing chosen)", 40)
            ok = bool(chosen and lesson.id in chosen)
            report.add(f'"{name}" picks {lesson.id} ({lesson.level})', ok, began, chosen or "nothing", out)
            if ok:
                run_lesson(log, say, report, wrong_at=0, answer_pause=pause, out=out)
        log.wait_for(r"^listening: ", 90)
        time.sleep(1)
        began = time.monotonic()
        say(f"{group} English lesson")
        started = log.wait_for(r"^lesson: ", 25)
        at = started.split()[1] if started else ""
        found = lessons.builtin().get(at)
        report.add(f'"{group} English lesson" starts a {"/".join(levels)} lesson', bool(found and found.level in levels), began, started or "nothing started", out)
        if started:
            log.wait_for(r"^listen: ", 60)
            time.sleep(pause)
            began = time.monotonic()
            say("stop English lesson")
            stopped = log.wait_for(r"^lesson done: ", 40)
            report.add("  stopped by voice", bool(stopped and "(stopped)" in stopped), began, stopped or "still going", out)
    out(f"autotest (levels): {report.passed} of {len(report.steps)} passed")
    return report


# What the learner says in free talk: ordinary answers to an opening question.
FREE_TALK_LINES = (
    "I like reading books and playing football with my friends at the weekend",
    "Yesterday I cooked dinner for my family and we watched a film together",
)


def scenario_freetalk(log_path: str, *, voice: str | None = None, pause: float = 1.5, out=print) -> Report:
    """Free talk, through listening mode (any levels). "English conversation"
    must open a practice turn; each line the learner says must get a reply
    (the turn finishing, and the next one opening); then, when the learner
    goes quiet, the talk must end and listening mode must be back. The lamp's
    own words never reach this computer, so a reply is a turn that finished
    after the learner's line."""
    log = Log(log_path)
    say = speaker(voice)
    report = Report()
    out("autotest (free talk): speaking to the lamp from this computer; keep it next to the lamp, sound up")
    log.wait_for(r"^listening: ", 60)
    time.sleep(1)
    began = time.monotonic()
    say("English conversation")
    opened = log.wait_for(r"^(turn: |lesson: )", 30)
    if not report.add('"English conversation" opens a practice', bool(opened and opened.startswith("turn: ")), began, opened or "nothing", out):
        out(f"autotest (free talk): {report.passed} of {len(report.steps)} passed")
        return report
    # A turn is the lamp saying its line, then listening for the learner and
    # answering; it is logged when it opens. Answer once the lamp has said its
    # line (about 0.4 s a word), then a finished turn is the lamp's reply.
    spoken = opened.removeprefix("turn: ")
    for n, line in enumerate(FREE_TALK_LINES, 1):
        time.sleep(len(spoken.split()) * 0.4 + pause + 1)
        began = time.monotonic()
        say(line)
        answered = log.wait_for(r"^(turn: \(listening|talk: done)", 60)
        ok = bool(answered and answered.startswith("turn: (listening"))
        report.add(f"line {n} gets a reply", ok, began, answered or "no reply for 60 s", out)
        if not ok:
            break
        # The next turn opens listening at once; the reply was the lamp's last words.
        spoken = ""
    else:
        began = time.monotonic()
        ended = log.wait_for(r"^talk: done", 120)
        report.add("a quiet learner ends the talk", bool(ended), began, ended or "still talking after 120 s", out)
    began = time.monotonic()
    back = log.wait_for(r"^listening: ", 60)
    report.add("listening mode is back", bool(back), began, "" if back else "not back", out)
    out(f"autotest (free talk): {report.passed} of {len(report.steps)} passed")
    return report


# Things a person near the lamp says that aren't commands: none may start
# anything.
CHATTER = (
    "what a lovely day it is outside",
    "can you turn the music down a little",
    "I am going to the shop later",
    "English is a difficult language",
    "lesson",
)


def scenario_fuzz(log_path: str, *, voice: str | None = None, pause: float = 1.5, seed: int = 7415, out=print) -> Report:
    """Off-script speech, in a seeded random order, through listening mode
    (any levels): chatter must start nothing; a list answered with a lesson
    that isn't on it, or with silence, must end with nothing chosen; a lesson
    answered with silence and with talk over the lamp must go on and stop by
    voice; after each, listening mode must be back with no error."""
    import random

    rnd = random.Random(seed)
    log = Log(log_path)
    say = speaker(voice)
    report = Report()
    out(f"autotest (fuzz, seed {seed}): speaking to the lamp from this computer; keep it next to the lamp, sound up")

    def ready() -> None:
        log.wait_for(r"^listening: ", 120)
        time.sleep(1)

    def chatter() -> None:
        ready()
        line = rnd.choice(CHATTER)
        began = time.monotonic()
        say(line)
        started = log.wait_for(r"^(lesson: |list: |turn: )", 12)
        report.add(f'chatter "{line}" starts nothing', started is None, began, started or "", out)
        if started:
            log.wait_for(r"^lesson: ", 60)
            log.wait_for(r"^listen: ", 60)
            say("stop English lesson")

    def list_then(answer: str | None) -> None:
        ready()
        group = rnd.choice(("beginner", "intermediate", "advanced"))
        began = time.monotonic()
        say(f"list {group} lessons")
        listed = log.wait_for(r"^list: ", 25)
        if not report.add(f'"list {group} lessons" reads them', bool(listed), began, "" if listed else "no list", out):
            return
        log.wait_for(r"^list: said", 120)
        time.sleep(pause)
        began = time.monotonic()
        if answer:
            say(answer)
        ended = log.wait_for(r"^(lesson: |list: nothing chosen)", 45)
        report.add(f'list answered {"with " + repr(answer) if answer else "with silence"}: nothing chosen', ended == "list: nothing chosen", began, ended or "no end", out)
        if ended and ended.startswith("lesson: "):
            log.wait_for(r"^listen: ", 60)
            say("stop English lesson")

    def lesson_off_script() -> None:
        ready()
        began = time.monotonic()
        say("start my English lesson")
        started = log.wait_for(r"^lesson: ", 25)
        if not report.add('"start my English lesson" starts a lesson', bool(started), began, started or "nothing", out):
            return
        # First item: silence through both tries; it must be missed and go on.
        log.wait_for(r"^listen: ", 60)
        began = time.monotonic()
        missed = log.wait_for(r"^(feedback: |lesson done: )", 60)
        report.add("silence on an item is a miss, and the lesson goes on", missed == "feedback: missed", began, missed or "nothing", out)
        # Next item: talk over the lamp while it says the line, then answer.
        line = log.wait_for(r"^say: (New words|Say after me)", 60)
        say(rnd.choice(CHATTER))
        listen = log.wait_for(r"^(listen: |lesson done: )", 60)
        if listen and listen.startswith("listen: "):
            time.sleep(pause)
            began = time.monotonic()
            say(listen.removeprefix("listen: ").split("|")[0].strip())
            heard = log.wait_for(r"^(feedback: |say: Once more)", 30)
            report.add("talk over the lamp, then the answer is heard", heard == "feedback: right", began, heard or "nothing", out)
        log.wait_for(r"^listen: ", 60)
        time.sleep(pause)
        began = time.monotonic()
        say("stop English lesson")
        stopped = log.wait_for(r"^lesson done: ", 40)
        report.add("  stopped by voice", bool(stopped and "(stopped)" in stopped), began, stopped or "still going", out)

    steps = [chatter, chatter, chatter, lambda: list_then("pizza lesson"), lambda: list_then(None), lesson_off_script]
    rnd.shuffle(steps)
    errors_before = len([l for l in log.lines if l.startswith("lamp: ") and "connection" not in l])
    for step in steps:
        step()
    ready()
    errors = [l for l in log.lines if l.startswith("lamp: ") and "connection" not in l][errors_before:]
    report.add("no errors in listening mode", not errors, time.monotonic(), "; ".join(errors[:3]), out)
    out(f"autotest (fuzz): {report.passed} of {len(report.steps)} passed")
    return report

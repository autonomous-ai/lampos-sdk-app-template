# Example 1: the notes-taker

An app that **gathers information, packs it into a brief, and asks the lamp's brain to do something with it**: here, to describe it and write it to the owner's notes.

```sh
.venv/bin/python -u examples/notes-taker/notes_taker.py --seconds 60      # listens for a minute, then hands the brief to the brain
.venv/bin/python -u examples/notes-taker/notes_taker.py --print-only      # only prints the brief
```

## What it gathers (all as plain text, from the lamp's events)

time of day, who arrived and left and whether they looked at the lamp (grant `look`), sounds the lamp classed (`sound`), the lamp's name being called (`hear`),
the air (`air`), and what the lamp itself said (`speech`: can be personal, so ask the owner for that grant on purpose). A grant the owner did not give is skipped and named in the brief.

**No picture is taken or sent.** The SDK offers no camera description, so the brief has none; if you add one later, send words, never the image.
The brief is cut to the newest lines to fit the task's 2000 characters.

## Who does the task

`agent.task` hands the brief to **the lamp's own brain**: OpenClaw for the hackathon (the call is the same for any brain the lamp runs: Claude Code works the same way through it).
It prints `task.progress` as the brain works and `task.done` (the brain's last words, untrusted text) when it ends. The owner gives the `agent` grant in the app; the lamp allows one task a minute and 20 a day.

## Status

- **`agent.task` (lampOS #9130) is in the SDK this template pins** (`SDK_TAG`, `sim-2/mujoco-try`, which has merged `lamp-voice`) and reaches stable with the next promote; an older SDK prints the brief and says so. It needs the `agent` grant, never pre-ticked: pair with `--grants` listing it and the defaults.
- On the **virtual lamp** the brain is a stand-in that only shows the shape of the events ("stand-in brain on the virtual lamp: no real agent ran"). The real brain (OpenClaw) runs on a real lamp; on the virtual lamp it comes only once OpenClaw runs in the container, which is not the case yet.
- Tested: the brief and the events on the fake lamp; the task path against the fake lamp and the virtual lamp's stand-in brain (see `tests/test_notes_taker.py`; skipped on an SDK without `agent_task`).
- **With OpenClaw the answer text does not reach `task.done` yet:** the steps and the end arrive, but `result` comes back empty, so the example prints "finished:" with nothing after it. The brain still does the work.
- A JavaScript twin is not written yet.

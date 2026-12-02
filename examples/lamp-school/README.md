# Example: Lamp School, a chat that teaches the lamp a move

Lamp School is a page where you talk to the lamp: say a move or a feeling ("a sneaky peek"), the lamp tries it on its desk, you say what
should change, and say "good lamp" to keep it. Run beside the virtual lamp, every move it makes is played on the virtual lamp too, through
the SDK, as any app plays one. The moves you keep ship as a small app.

## Run it (one command)

```sh
scripts/lamp-school.sh        # the page on http://127.0.0.1:5273, its backend on 8810
```

It needs Node 24, pnpm (or npx), and a virtual lamp paired once for this folder (the script prints the one line, with your own code and pin
left for you to fill in). It says in one line which AI the chat uses:

- **your Claude subscription**, if Claude Code is installed and signed in on this computer (the first choice, and nothing else is set);
- only if it is not, **the team's free AI**: the relay key the virtual lamp already holds, read into the page's process alone, never printed,
  never pasted again.

Tap a move in the row at the foot, or say a new one in the chat: the lamp on the page and the virtual lamp move together.

## Ship what you taught as an app

```sh
scripts/ship-moves.sh my-moves                 # makes my-moves/: moves/*.json, play_moves.py, a README
.venv/bin/python my-moves/play_moves.py        # a plain program, no app push
```

`play_moves.py` plays one of the moves when someone arrives, when the lamp is tapped or petted, or when it hears "show me a move": one a
minute at most (a lamp that dances at every face reads as a machine). Each move is checked first with the lamp's own rules
(`lampos.moves.move_why`); a move the lamp would refuse, or a lamp that is private or asleep, is said in one line and the program goes on.
`--list` shows the moves, `--play NAME` plays one, `--moves DIR` reads another folder. Grants: `body`; `look` for the arrival, `hear` for the
phrase. Three taught moves are here as samples (`moves/`: big_idea, peekaboo, champion), made by Lamp School and fitted to what a lamp takes today.

Where the lamp is after a move: standing. A move's frames are counts from the standing pose and end at zero, so it ends where the body
stands (the elbow rests near 53 degrees, not at 0: 0 is the folded arm). The body stands up for the first move and folds again after a
quiet quarter of an hour; a first move from a folded arm takes about 5 s longer than it lasts for that reason.

A move is a small file, the body's own move format: `{"name": "big_idea", "step_ms": 40, "frames": [[0, 0, 0, 0, 0], ...]}`, five joints
(head pitch, head roll, base yaw, shoulder, elbow) as counts from the standing pose, 1.5 to 10 s long, standing at both ends.

## What is where

- Lamp School itself is lampOS's `lamp-school/` (the Reviewer's code); `setup.sh` fetches it with the SDK. Its one addition for this example:
  with `LAMP_SCHOOL_LAMP` set (a pairing folder) a move the page plays is also played on that lamp, and `LAMP_SCHOOL_EXPORTS` names the folder
  where kept moves are written as these files. Unset, it is as it was.
- `examples/lamp-school/play_moves.py` is the app. `tests/test_lamp_school.py` runs it on the fake lamp.

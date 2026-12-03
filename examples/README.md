# Examples

| Folder | What it is |
|---|---|
| `lamp-only/` | the smallest program, in Python and JavaScript |
| `notes-taker/` | gathers what the lamp noticed and asks its brain to write it to the owner's notes |
| `lamp-school/` | a chat that teaches the lamp a move |
| `ship-an-app/greeter/` | an app that runs ON the lamp; see [ship an app](../docs/ship-an-app.md) |
| `ros-hello/` | the same kind of app with the ROS-style interface (`import lampos.ros as lamp`, grant `bus`); needs an SDK that has `lampos.ros` |
| `lamp-learn/` | a public app: language lessons (below) |
| `02-coming/` | the place for the next example |

## lamp-learn: language lessons, a public app

`examples/lamp-learn/` is the lamp-learn app (Apache-2.0), copied in unchanged with its own `LICENSE` and README. It is a real app built on the lampOS SDK: lessons in TOML (A1 to C2), drills where the lamp says a line and listens for it, new words, a free practice talk, and a score per learner. Read it to see how a bigger app is put together: the lamp calls it uses (`say`, `phrase.heard`, `light`, `gesture`, `start_turn`), the limits it works within (16 phrases of 8 letters or more), and how it is packaged for the Store (`app/build_package.py`, then `lamp app check`).

It needs **Python 3.11 or newer** (the template itself needs 3.10). Try it on the virtual lamp, with the lamp running and paired (`scripts/lamp.sh`, [docs/setup.md](../docs/setup.md)):

```sh
.venv/bin/pip install --no-deps -e examples/lamp-learn      # the SDK is already in .venv/
.venv/bin/lamp-learn run en-a1-greetings -v                  # the lamp says "Say after me: good morning", then listens
scripts/lamp.sh sim hear "good morning"                      # you answer; one `sim hear` per asked phrase
```

`sim hear` reaches only an app's `phrase.heard` event ([FAQ](../docs/faq.md)), which is exactly what a drill listens for, so a whole lesson can be answered from the terminal. Each asked phrase is printed as `listen: ...`; answer after the lamp has finished saying the line. Tried on the virtual lamp: all five drills right in 37 s (one `sim hear` each, sent once the lamp was listening); the lamp's voice and a real learner's speech were not tried.

Check and pack it as a Store app (nothing is signed or submitted; the Store signs at approval):

```sh
.venv/bin/python examples/lamp-learn/app/build_package.py --out /tmp/lamp-learn-dist
.venv/bin/lamp app check /tmp/lamp-learn-dist/lamp-learn-*.tar      # "ok, an app (format 2)"
```

Its own 80 tests (voice, MCP server, fuzz; about 4 minutes) run in its folder: `cd examples/lamp-learn && pip install -e '.[test]' && pytest`. The template's quick check of it is `tests/test_lamp_learn_example.py`.

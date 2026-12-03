# FAQ

One line per problem. Read the exact message first: a lamp's refusal says why. Never commit a code, pin or key: your agent may pair with the code you give it and put your key in `.env`, but it never prints them back.

## Setup and the virtual lamp

| Problem | Fix |
|---|---|
| The build is killed (6 GB Docker) | Give Docker more memory (Settings, Resources) and run it again: the build picks its compile jobs from Docker's memory itself. `LAMPOS_BUILD_JOBS=1` only overrides it. |
| `git: 'lfs' is not a git command`, a blank 3D page, or the build says "Git LFS pointer" | Install git-lfs, run `git lfs install` once, then `./scripts/update.sh` (or `cd .vendor/lampOS/lampOS && git lfs pull`) and start again. |
| The page asks for a key | The current branch's page needs none: `./scripts/update.sh`, rebuild, open exactly `http://localhost:PORT/` as printed. |
| A port is taken | `LAMPOS_DOOR_PORT=N LAMPOS_PAGE_PORT=N scripts/lamp.sh ...` (or the same names in `.env`); the printed pair line shows the new door port. |
| `./scripts/update.sh` moved lampOS | It says "Now rebuild the lamp": Ctrl-C the lamp, `scripts/lamp.sh --build --body mujoco`, then pair again. A start without `--build` keeps running the old image. |

## The relay key and the voice

| Problem | Fix |
|---|---|
| The key is set but "say this" is silent | The lamp reads the key only when it starts: edit `.env`, Ctrl-C the lamp, `scripts/lamp.sh` again, then pair again. The start says whether the real or the stand-in voice started. |
| "a voice service refused this lamp's key" | It must be the team's **relay key** (`RELAY_KEY=` in `.env`, or `scripts/lamp.sh keys set relay`), not a DeepSeek or OpenAI key. Restart the lamp. |
| The voice stops after a while | Refresh the page, Ctrl-C and start the lamp again; rebuild once with `--build` for the voice fix. |
| An app's `say` answers ok but nothing is heard on the page | A browser may hold a page's sound until you click it: click the page once. The microphone switching itself off: reload and allow it again. |
| `scripts/lamp.sh sim hear "..."` gets no answer | It reaches only the apps' `hear` event, not the voice or OpenClaw. To talk to the lamp, use the page's microphone. |

## Pairing and connecting

| Problem | Fix |
|---|---|
| `lamp pair ... --grants` is refused | `lamp pair` has no `--grants`. Grants go where the code is made: `scripts/lamp.sh pair --name my-app --grants body,light,look` (virtual lamp), the ticks in the phone app (real lamp). |
| The app cannot connect after a restart | A restarted virtual lamp has a new identity: pair again (`scripts/lamp.sh pair --name my-app`; a code lives 5 minutes). |
| After pairing again, `lamp hello` says `not_paired` or `wrong_lamp` | An older pairing at the same host and port is picked first. `lamp pair` now asks it (a `hello`) after the new one is kept, and removes it only when that lamp says this computer is no longer paired with it, or, at a loopback address (`127.0.0.1`, `localhost`: a virtual lamp that restarted under a new id), when another lamp answers there now (`replaced the old pairing with <old id>`); `./scripts/update.sh` gets an SDK that does. On a LAN address another lamp answering keeps it (the old lamp may have moved), and so does a pairing that still answers (a relay to a real lamp) or does not answer (`kept the old pairing with <old id>`): `lamp unpair <old id>` in the same `LAMPOS_HOME` removes it, then `lamp hello`. |
| `ConnectionResetError` when an app connects, while OpenClaw has been working | The lamp takes at most 16 connections from one computer (128 in all), and OpenClaw's lamp-mcp closes its own after 60 s idle. On an older build the limit was 4 and a run's lamp-mcp kept one open: `./scripts/update.sh`, then rebuild (`scripts/lamp.sh --build`) and pair again. |
| A call is refused (`no_grant`, `private`, `busy`, `rate`, `no_lease`) | Normal: the lamp says no on purpose. `no_grant`: pair again asking for the grant. `no_lease`: a look needs `async with lamp.lease("body", why=...)`. |
| The lamp will not look / "the eye is shut" | The camera must be on, and the program paired with the `camera` grant. |

## OpenClaw and `agent.task`

| Problem | Fix |
|---|---|
| `agent_task` does not exist | The SDK is older than `agent.task`: `./scripts/update.sh`. |
| The agent answers the time in UTC | Fixed in lampOS 8d68784 (the host's time zone reaches OpenClaw): `./scripts/update.sh`, rebuild with `--build`. |
| `agent.task` refused as `off` on a real lamp | That lamp does not take tasks from a computer, or its agent is not OpenClaw ([real-lamp.md](real-lamp.md)). |
| First answer slow in China | The lamp takes the China route there; about 5 seconds is normal. |

## Real lamps and shipped apps

| Problem | Fix |
|---|---|
| Nothing happens on a real lamp / `cannot reach a lamp` | `scripts/check-lamp.sh`. Developer access must be on in the phone app; the lamp may be asleep (tap its head); the computer must be on the lamp's own network. |
| Wi-Fi cannot find `lamp-xxxx.local` | Pair by address: `lamp pair CODE --pin PIN --host <the lamp's IP> --name my-app`. |
| `refused: app push is not on this lamp` | The virtual lamp cannot run apps; push to a real lamp, or try the steps on `lamp fake` ([ship-an-app.md](ship-an-app.md), 3b). |
| An app needs a package | There is no pip on the lamp and it runs `python3 -I`: put pure-Python packages inside the app's `src/` (`pip install --target src PKG`); only pure Python, and the whole package must stay inside the app's 4 MiB limit. |
| An app with `"net": true` cannot reach a machine at home | By design: `net` opens the public internet only; the lamp itself, the home network (192.168.x, 10.x, 172.16-31.x) and link-local addresses stay blocked. |

Still stuck: `.venv/bin/lamp hello` (paired? which grants?), the lamp's terminal output, and the SDK README in `.vendor/lampOS/lampOS/sdk/python/README.md`.

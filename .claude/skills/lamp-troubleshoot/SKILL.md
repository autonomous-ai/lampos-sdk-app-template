---
name: lamp-troubleshoot
description: >-
  Use when something is wrong with the virtual lamp or an app: the build is killed, the voice stops or never starts (a key set while the lamp runs), the lamp will not look, a call is refused, the app cannot connect or pair, the page is blank or asks for a key, a port is taken, the key is refused. First aid and a one-line FAQ.
---

# First aid

Before anything else: read the exact message. A lamp's refusal says why. **Never ask the person to paste a code, pin or key into the chat.**

| Problem | Fix |
|---|---|
| The build is killed (6 GB Docker) | Give Docker more memory (Settings, Resources) and run it again: the build picks its compile jobs from Docker's memory itself. `LAMPOS_BUILD_JOBS=1` only overrides it. |
| The key is set but the lamp has no voice ("say this" is silent) | The lamp reads the key only when it starts, so a key set while it runs is not used yet: edit `.env`, Ctrl-C the lamp and start it again with `scripts/lamp.sh` (seconds, no `--build`; it stores the changed key first), then **pair again** (a restarted lamp has a new identity). The start says whether the real voice or the stand-in voice started. |
| The voice stops after a while | Refresh the page, then Ctrl-C and start the lamp again; rebuild with `--build` once so the image has the voice fix. Without a relay key the lamp has no voice by design. |
| "a voice service refused this lamp's key" | The key must be the team's **relay key**, not a DeepSeek or OpenAI key: `RELAY_KEY=` in `.env` (then `scripts/lamp.sh` stores it), or `scripts/lamp.sh keys set relay` (hidden prompt, on its own), then restart the lamp. If the whole step 2 block was pasted at once, the key may be a command line: run it again. |
| The lamp will not look / "the eye is shut" | The lamp's camera must be on, and a program that wants the picture is paired with the `camera` grant: make the code with `scripts/lamp.sh pair --name my-app --grants body,light,look,camera` (`lamp pair` has no `--grants`) and pair again. |
| The microphone switches itself off | Reload the page and allow the microphone again; it then reconnects by itself after a hiccup. |
| A call is refused (`no_grant`, `private`, `busy`, `rate`, `no_lease`) | Normal: the lamp says no on purpose. `no_grant`: pair again asking for the grant. `no_lease`: a look needs `async with lamp.lease("body", why=...)`. |
| Nothing happens on a real lamp / `cannot reach a lamp` | `scripts/check-lamp.sh` first. The door is off until the owner turns developer access on in the app; the lamp may be asleep (tap its head); the computer must be on the lamp's own network (not a guest Wi-Fi). `agent.task` refused as `off`: that lamp does not take tasks from a computer, or its agent is not OpenClaw (`docs/real-lamp.md`) |
| The app cannot connect after a restart | Pair again (`lamp unpair` first forgets the old pairing, in the same `LAMPOS_HOME`): a restarted virtual lamp has a new identity (`scripts/lamp.sh pair --name my-app`, run in the template's folder; a code lives 5 minutes). |
| `git: 'lfs' is not a git command`, a blank 3D page, or the build says "Git LFS pointer" | Install git-lfs first, then run `git lfs install` once (a computer where it never ran leaves 133-byte pointer files even after `lfs pull`) (the release tarball into `~/.local/bin` works without sudo). Then `cd .vendor/lampOS/lampOS && git lfs pull` (or `./scripts/update.sh`), start again. |
| The page asks for a key | The current branch's page needs none. `./scripts/update.sh`, rebuild, open exactly `http://localhost:PORT/` as printed. |
| A port is taken | `LAMPOS_DOOR_PORT=N LAMPOS_PAGE_PORT=N scripts/lamp.sh ...` (or the same names in `.env`) (in `.vendor/lampOS/lampOS`); the printed pair line shows the new door port. |
| The venue's Wi-Fi cannot find `lamp-xxxx.local` | Pair by address: `lamp pair CODE --pin PIN --host <the lamp's IP> --name my-app`. |
| `agent_task` does not exist | The SDK in `.vendor` is older than `agent.task`: run `./scripts/update.sh`, or check with `getattr(lamp, "agent_task", None)`. |
| First answer slow in China | The lamp takes the China route there; about 5 seconds for a first answer is normal. |

More, by topic: `docs/faq.md`. If it is none of these: `.venv/bin/lamp hello` (is it paired, with which grants?), the lamp's terminal output, and the SDK README in `.vendor/lampOS/lampOS/sdk/python/README.md`.

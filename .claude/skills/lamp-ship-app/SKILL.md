---
name: lamp-ship-app
description: >-
  Use when the person wants an app to run ON a real lamp (not on their computer): turn a program from this template into an installable app, check and pack it, push it to their own lamp, or submit it to the Skills Store. Also for "package", "ship", "publish", "install on my lamp", "app.json", "lamp app push/submit".
---

# Shipping an app to a lamp

Two ways to run on a real lamp, both fine: keep the app on the person's computer and drive a paired lamp (`docs/real-lamp.md`), or ship it onto the lamp (`docs/ship-an-app.md`) so it runs when the computer is off. Offer both; shipping is not the only way.

The steps and reasons are `docs/ship-an-app.md`; read it first. The example is `examples/ship-an-app/greeter` (a folder with `app.json` and `src/greeter/app.py`). **Do not guess a manifest field or a command:** the contract is `.vendor/lampOS/lampOS/docs/apps.md` and the commands are in `.vendor/lampOS/lampOS/sdk/python/README.md` ("Publish your app", "Push it to your own lamp"). Run `.venv/bin/lamp app --help` to see what this SDK has (`check pack submit status request-public studio push list remove`).

**Say first, plainly: the virtual lamp cannot run apps.** `lamp app push` to it answers `refused: app push is not on this lamp`. Check, pack and the tests work on the computer; running needs a real lamp.

## Steps

1. **Turn the program into an app** (copy `examples/ship-an-app/greeter` and change it):
   - Connect with `Lamp.connect_app()`, never `Lamp.connect()` (an installed app has no pairing).
   - Python's standard library and `lampos` only (the lamp runs it isolated: nothing from `.venv`).
   - No `agent_task`: no app can hold the `agent` grant. Drop that part, or keep that program on the computer.
   - `app.json`: `name` (lower case, `-`, 24 characters at most), `title`, `version`, `min_build`, `runtime` (`python3`, `entry` = the dotted module under `src/`), `grants` (only what the code uses; not `agent`, `remember`, `turns` or `report` unless a lampOS doc says the app may), `net`, `logs`, `triggers` (`[]` if none). `help` (optional, `{"en": "one to three plain sentences"}`, English required, 300 bytes, no quotes or links) needs a recent SDK: if check says `unknown field 'help'`, run `./scripts/update.sh`.
   - A light's level is 1 to 5 (a wrong one is refused with no words).
2. **Check:** `.venv/bin/lamp app check FOLDER`. Fix every error it prints. Exit 1 means refused.
3. **Pack:** `.venv/bin/lamp app pack FOLDER` writes `NAME-VERSION.tar`, **unsigned**. Never try to sign it: the Store signs at approval.
4. **Try push, update, list and remove with no real lamp:** `lamp fake --everything` in one terminal (with `LAMPOS_HOME` set to a folder of its own), then `lamp app push|list|remove` in another with the same `LAMPOS_HOME` (`docs/ship-an-app.md`, 3b). It proves the commands, not the lamp.
4a. **Whole path on a real lamp, one command:** `scripts/ship-check.sh <lamp id or host>` (docs/ship-an-app.md, 4b): hello, check, pack, push, list, update, remove, a refused grant; PASS/FAIL per step. Ask the person before running it: the lamp speaks.
4b. **Test on the computer:** `.venv/bin/pytest tests/test_ship_an_app.py` shows how to run the app against the fake lamp's app socket (`FakeLamp(app=True, app_name=..., app_grants=(...))`, then `Lamp.connect_app(path=fake.app_path)`). Copy that test for the new app.
5. **Push to the person's own lamp** (no Store, no yes at the lamp): `export LAMPOS_HOME=<the real lamp's folder>`, then `.venv/bin/lamp app push FOLDER`. It needs a **real** lamp paired with the **`skills` grant** and every grant in the manifest; apps on (`LAMP_STORE_APPS=on`, the product's default); the person's computer on the lamp's network. `lamp app list` and `lamp app remove NAME` manage them. **Ask the person before pushing to any lamp that is not theirs.** If the push says `apps are off on this lamp` or `app push is not on this lamp`, say so: that is the lamp's software.
6. **Store:** `lamp login` (the person types the emailed code themselves), `lamp app submit FOLDER --icon icon.png --cover cover.png --title "..."` (icon PNG 1024x1024, cover PNG 1600x900, 2 MB each), `lamp app status`, and `lamp app request-public ID` only for an approved app. A new change needs a higher `version`. **Never submit without the person saying yes** (it goes to production), and never ask them to paste a login code or token into the chat.

7. **After install** (say plainly what does not exist): `lamp app list` shows only the apps *this computer* pushed (name, version, running or stopped); there is no command that lists a lamp's Store apps. `lamp app remove NAME` removes only your own pushed apps; a Store app is removed by the owner in the phone app. **Update:** raise `version` in `app.json`, then `lamp app push` again (own lamp: replaces it) or `lamp app submit` again (Store: reviewed and signed again; the owner says yes to the update). `lamp app status` shows review and listing; `lamp app request-public ID` asks to go public once approved. **There is no withdraw, unlist, make-private or delete for a Store submission**; if the person wants one, tell them to ask the Store's staff.

## Rules

- Say what you did and what you did **not** try (no real lamp, no Store account: say "not tried").
- Never put a pairing, a code, a pin or a token in a file or in git.
- Stop a running program with Ctrl-C, never `pkill -f`.

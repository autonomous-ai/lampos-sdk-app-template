# Ship an app: package it and run it ON a real lamp

Two ways to run on a real lamp, both fine: keep the app on your computer and drive a paired lamp ([real-lamp.md](real-lamp.md)), or ship it onto the lamp ([this page](ship-an-app.md)) so it runs when your computer is off.

Everything else in this template runs **on your computer** and talks to a lamp over the network. An **app** runs **on the lamp itself**, as its own unprivileged service, and stays there when your computer is off. This page takes one app from this template (`examples/ship-an-app/greeter`) from a folder to a lamp, two ways: pushed to **your own lamp**, and submitted to **the Store**.

**The virtual lamp cannot run apps.** The container (`scripts/lamp.sh`) has no apps helper: `lamp app push` answers `refused: app push is not on this lamp` (checked on the container built from this template's branch). Everything up to the push you can do and test on your computer; the push needs a real lamp.

The contract behind this page is lampOS `lampOS/docs/apps.md` (the package, the manifest, what the lamp checks); the commands are in the SDK's `sdk/python/README.md`, "Publish your app" and "Push it to your own lamp". If they disagree with this page, they win.

## 1. What changes when a program becomes an app

`app/watcher.py` is a program: it uses a pairing, so it connects with `Lamp.connect()`. An installed app has **no pairing, key or token**; the lamp knows it by its own process and gives it the grants in its manifest. So:

| | a program (`app/watcher.py`) | an app (`examples/ship-an-app/greeter`) |
|---|---|---|
| connects with | `Lamp.connect()` (a pairing in `LAMPOS_HOME`) | `Lamp.connect_app()` (the socket the lamp made for it) |
| grants come from | the owner, at pairing | its `app.json`, shown to the owner |
| `agent` grant (hand OpenClaw a task) | yes, if paired with it | **none**: no app can hold it, so drop `agent_task` |
| libraries | your `.venv` | Python's standard library and `lampos` only (the lamp runs it isolated, `python3 -I`; nothing from your `.venv` is there) |
| where the code is | anywhere | `src/<module>/...` in the package |

The greeter is `watcher.py`'s nod, rewritten that way. Read `examples/ship-an-app/greeter/src/greeter/app.py` (about 40 lines): the only new line is `Lamp.connect_app()`.

## 2. The folder

```
examples/ship-an-app/greeter/
  app.json                   # the manifest, without format, kind and files (pack adds them)
  src/greeter/__init__.py    # your Python: the entry module must be here
  src/greeter/app.py
```

Optional folders: `assets/` (WAV clips, 16-bit mono 24 kHz, 10 s at most) and `skills/<name>/` (companion skills). Nothing else is allowed in a package.

```json
{
  "name": "greeter",
  "title": "Greeter",
  "version": "1.0.0",
  "min_build": 1,
  "runtime": { "name": "python3", "entry": "greeter.app" },
  "grants": ["body", "light", "look"],
  "net": false,
  "logs": false,
  "triggers": []
}
```

- `name`: lower case, digits and `-`, starts with a letter, 24 characters at most; it is the lamp's name for the app and the folder's name in the package.
- `title`: 1 to 40 characters; the lamp says "stop the *title* app".
- `version`: `MAJOR.MINOR.PATCH`. **Raise it for every change you send**: the Store refuses a version it already has with other bytes, and a lamp installs only a newer one.
- `runtime.entry`: the dotted module the lamp runs (`greeter.app` is `src/greeter/app.py`, or a package with `__init__.py`).
- `grants`: only what the app uses. The 14 the door knows (`body`, `light`, `speak`, `look`, `hear`, `sound`, `skills`, `air`, `device`, `camera`, `microphone`, `speaker`, `notes`, `speech`); never `agent`. `camera` and `microphone` need a reason an owner will accept. A call without its grant is refused `no_grant`.
- `net`, `logs`: yes/no switches outside `grants`, both off unless you set them; the owner is told what an app switches on.
- `triggers`: required; `[]` if the app has none. Phrases and triggers need `hear`.
- `min_build`: the lowest lamp build the app runs on; `1` runs wherever apps do. Raise it if the app uses a newer manifest field.
- `settings` (a page the owner fills in) and `phrases` also exist: lampOS `docs/apps.md`.
- `help` (optional): how the app is used, one to three plain sentences by language, for example `"help": {"en": "Greets a person who walks in with a nod and a warm light."}`. English is required; each language is 1 to 300 bytes on at most 3 lines, with no quotes, markup or links. `lamp app check` says which rule it breaks. An older SDK refuses `help` as `unknown field 'help'`: run `./scripts/update.sh` to get the one that knows it.

## 3. Check and pack (on your computer)

Both need the SDK in `.venv/`: `scripts/lamp.sh` installs it on its first run, or `./scripts/setup.sh` alone ([setup](setup.md)). No lamp, no network.

```sh
.venv/bin/lamp app check examples/ship-an-app/greeter   # "greeter: ok, an app (format 2)", or each error and warning (exit 1)
.venv/bin/lamp app pack  examples/ship-an-app/greeter   # greeter-1.0.0.tar, its size and sha256; UNSIGNED
.venv/bin/lamp app check greeter-1.0.0.tar              # the same check on the packed tar
```

`pack` never signs: the **Store signs a package at approval**; a developer never does. `.venv/bin/pytest tests/test_ship_an_app.py` runs the greeter the way a lamp would, against the fake lamp's app socket, and checks that the folder checks, packs unsigned and pushes to a fake lamp.

## 3b. Try push, update, list and remove on a fake lamp (no real lamp needed)

The SDK ships a fake lamp that answers the same protocol and keeps the apps pushed to it. It is not the lamp's software (nothing runs, nothing is spoken), but every command of section 4 and 6 works on it, so you can learn the steps first. Two terminals, in the template's folder:

```sh
# terminal 1: the fake lamp. It pairs this computer in the folder you name, then waits (Ctrl-C ends it).
export LAMPOS_HOME=$HOME/.lampos-fake
mkdir -p -m 700 "$LAMPOS_HOME"
.venv/bin/lamp fake --everything

# terminal 2: the same LAMPOS_HOME
export LAMPOS_HOME=$HOME/.lampos-fake
.venv/bin/lamp app push examples/ship-an-app/greeter     # "greeter 1.0.0 pushed, running"
.venv/bin/lamp app list                                   # greeter  1.0.0  running
# change the code or app.json, raise "version" to 1.0.1, then:
.venv/bin/lamp app push examples/ship-an-app/greeter     # "... pushed, replacing the one before, running"
.venv/bin/lamp app remove greeter                        # "greeter removed"
```

What the fake does **not** tell you: the real lamp's 10-second gap between pushes, its apps switch (`LAMP_STORE_APPS`), the `skills` grant a real pairing may lack, and whether your code runs under `python3 -I` on the lamp. `.venv/bin/pytest tests/test_ship_an_app.py` covers the app's own behaviour.

## 4. Push it to your own lamp

No Store, no yes at the lamp: **the pairing is the owner's yes**. Needs:

1. **A real lamp** your computer is paired with, **with the `skills` grant** (the app's pairing screen calls it "can put skills on the lamp that run on their own"). Pair with it: `scripts/pair-lamp.sh lamp-xxxx.local`, with the owner ticking `skills` ([real-lamp.md](real-lamp.md)). The pairing must also hold every grant the app's manifest lists (`greeter`: body, light, look).
2. **Apps switched on on the lamp.** The lamp's product build has `LAMP_STORE_APPS=on` in its control, cloud and apps units (on by default since 20 Nov). A lamp without it answers `refused: apps are off on this lamp`; a lamp without its apps helper (the virtual lamp) answers `app push is not on this lamp`. That is the lamp's software, not something your computer changes.
3. **Be on the lamp's own network**, like any paired computer.

```sh
export LAMPOS_HOME=$HOME/.lampos-real      # the folder you paired the real lamp into
.venv/bin/lamp app push examples/ship-an-app/greeter     # checks, packs, sends: "greeter 1.0.0 pushed, running"
.venv/bin/lamp app list                                   # the apps THIS computer pushed
.venv/bin/lamp app remove greeter
```

- `push` checks on your computer first and refuses before sending a byte: a check error, a **signed** tar (a pushed app is unsigned), a package over **4 MiB**, a pairing without `skills`, or a grant your pairing does not hold.
- On the lamp it starts at once; it says one line aloud ("Greeter is on, from your computer. To undo, remove it in the app.") and shows in the phone app as "From your computer". The owner can remove it there too.
- A push of the same name from the same computer **replaces** it, any version. It never takes a Store app's name or another computer's.
- Limits: one push at a time, one every 10 s and 20 an hour per computer.
- If the owner revokes your computer, your apps on the lamp are **stopped** (not removed); if they narrow your pairing so an app asks a grant you no longer hold, that app is stopped. Re-pair and push again.
- Not tested for this page: a push to a real lamp (only the refusal on the virtual lamp, the check, the pack and the fake lamp's push were).

## 4b. Check the whole path in one command

`scripts/ship-check.sh <your lamp's id or host>` (for example `scripts/ship-check.sh lamp-ee17.local`) walks sections 3, 4 and 6 for you against your real lamp and prints one line per step with its time, then a table and `PASS` or `FAIL`. SDK only: no ssh, nothing installed on the lamp except a throw-away app called `shipcheck` (the greeter under another name), which it removes again, also when a step fails.

Steps: `hello` (the lamp's build and your grants; it **stops** with what to do if the pairing lacks `skills` or the lamp has apps off), `greeter` (the greeter attached to a virtual lamp paired in the same `LAMPOS_HOME`, skipped when there is none), `check`, `pack`, `push` (waits until the lamp lists it running), `list`, `update` (1.0.1 over 1.0.0), `remove`, and `no-grant` (an app asking a grant your pairing lacks is refused). The lamp speaks its "is on, from your computer" line aloud at each push: do it with the person in the room. Pairing is the person's step (code and pin typed by them): `scripts/pair-lamp.sh <host>`, grants `body, light, look, skills`.

For an agent: *Pair `lamp-ee17` with the code I give you (grants body, light, look, skills), then run `scripts/ship-check.sh lamp-ee17.local` and send me the table.*

## 5. Ship it to the Store

For any lamp, not just yours. The review is by people, and an owner installs from the phone app.

```sh
.venv/bin/lamp login                                  # your Autonomous account: an emailed code, never a password
.venv/bin/lamp app check  examples/ship-an-app/greeter
.venv/bin/lamp app submit examples/ship-an-app/greeter --icon icon.png --cover cover.png --title "Greeter"
.venv/bin/lamp app status                             # id, name and version, review, listing, the reviewer's note
.venv/bin/lamp app request-public ID                  # an approved app only; staff decide, after a test on a lamp
.venv/bin/lamp app studio                             # the same, as a page on this computer
```

- `submit` checks and packs a folder itself (a packed `.tar` goes as it is). `--icon`: a PNG, exactly 1024x1024, 2 MB at most; `--cover`: a PNG, exactly 1600x900, 2 MB at most; `--title` up to 100 characters, plain text; `--description` up to 1000 (the README if left out). A refusal there costs none of the day's attempts.
- A first version waits for review and is **unlisted**: `pending`, then `approved` (the Store signs it) or `rejected` (the reviewer's note says why: fix it, raise `version` if the package changes, submit again). Only an approved app can ask to go `public`, and staff decide.
- A new version: raise `version`, check, submit again. A new version of a public app keeps its listing and still waits for review.
- Limits per account, per day: 10 accepted uploads, 30 attempts, 3 asks to go public.
- The sign-in token is kept in `~/.config/lampos/store.json` (under `$LAMPOS_HOME` when it is set), a 0600 file in a 0700 folder, and never goes in git; `lamp logout` forgets it. Sign in as yourself: a lamp's key is refused.

The Store's refusals and what each means are a table in the SDK README ("The Store's refusals"): `lamp_package_invalid` (fix what the message names), `skill_version_exists` (raise `version`), `skill_name_exists` (another account owns the name: choose another), `skill_media_invalid` (icon or cover is the wrong PNG size), `developer_*_limit` (try tomorrow), `unreachable` (try later).

## 6. After it is installed: list, update, remove, status

What the SDK really has, and what it does not:

| you want to | on your own lamp (pushed) | through the Store |
|---|---|---|
| see what is installed | `lamp app list`: **only the apps this computer pushed**, one line each: name, version, running or stopped | `lamp app status`: your submissions (id, name and version, review, listing, the reviewer's note). **No command lists what is installed on a lamp from the Store**; the owner sees that in the phone app |
| update | raise `version` in `app.json` and `lamp app push` again: it **replaces** the app (any version, even an older one) | raise `version`, check, `lamp app submit` again: a review and a signing again, and a lamp installs only a **newer** version than it has. The owner's yes is asked for an update too (only what is newly asked, such as a new grant, is said back). How a lamp learns a new Store version is not described by the SDK |
| remove | `lamp app remove NAME` (only your own pushed apps), or the owner in the phone app | **no developer command.** The owner removes it in the phone app |
| stop and start | none from the computer; the owner stops or starts it in the phone app | same |
| go public | not a thing: a pushed app is for your lamp only | `lamp app request-public ID` after `approved`; staff decide. Asking again changes nothing |
| withdraw, unlist or make private again | not a thing | **does not exist** in the SDK or the Store's developer calls: you can only ask to go public, never take it back. Ask the Store's staff |
| delete a submission | not a thing | **does not exist** |

`lamp app status` states: review `pending`, `approved` or `rejected` (with the reviewer's note); listing `unlisted` or `public`; and "public asked" once you asked. `lamp app list` and `lamp app remove` need the real lamp paired with `skills` (section 4); `status` and `request-public` need `lamp login`.

## What was tried for this page, and what was not

Tried, with the SDK at lampOS `sim-2/mujoco-try` 2611b3bf93: `lamp app check` and `lamp app pack` on the greeter and on its packed tar; the greeter running as an installed app against the fake lamp's app socket (`FakeLamp(app=True)`); a push, list and remove on the fake lamp; and a push to the virtual lamp, which refused as above. **Not tried:** a push to a real lamp, `lamp login` and `lamp app submit` (they need a lamp with apps on, and your account and the Store).

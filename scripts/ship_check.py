"""Does the shipping path work, end to end, on THIS computer and a real lamp? SDK only: no ssh, no root on the lamp.

  scripts/ship-check.sh lamp-ee17.local          (the real lamp's id or host, paired with `skills`)

It never prints a key, a code or a pin. It pushes a throw-away app named `shipcheck` (the greeter under another name,
so a greeter you already installed is left alone) and removes it again, also when a step fails.

  0 hello      the real lamp's build and grants; stops if the pairing lacks `skills` or the lamp has apps off
  1 greeter    the greeter attached to the virtual lamp paired here (skipped when there is none)
  2 check      lamp app check on the greeter folder
  3 pack       lamp app pack (unsigned)
  4 push       push 1.0.0, wait until the lamp says it runs
  5 list       the lamp lists it, running
  6 update     push 1.0.1 over it (the lamp keeps one version), list says 1.0.1
  7 remove     remove it; the list is empty of it
  8 no-grant   an app asking a grant this pairing lacks is refused (skipped when the pairing holds every grant)
"""

import asyncio
import json
import pathlib
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass

from lampos import Lamp
from lampos.app import GRANTS, check, pack
from lampos.errors import LampError
from lampos.keys import Keyring

ROOT = pathlib.Path(__file__).resolve().parent.parent
GREETER = ROOT / "examples/ship-an-app/greeter"
NAME = "shipcheck"
PUSH_GAP_S = 10.5  # the lamp lets a computer push once every 10 s
COMMON = ("camera", "microphone", "speaker", "hear", "air", "device")  # grants a pairing is likely to lack
LOCAL = ("127.0.0.1", "localhost", "::1")


@dataclass
class Row:
    step: str
    result: str  # PASS, FAIL or SKIP
    seconds: float
    note: str


def say(row: Row) -> Row:
    print(f"{row.step:<10} {row.result:<5} {row.seconds:7.2f}s  {row.note}", flush=True)
    return row


def test_copy(dest: pathlib.Path, version: str) -> pathlib.Path:
    """The greeter under the name `shipcheck`, at `version`, with an optional extra grant."""
    folder = dest / NAME
    shutil.copytree(GREETER, folder, ignore=shutil.ignore_patterns("__pycache__"))
    manifest = json.loads((folder / "app.json").read_text("utf-8"))
    manifest.update(name=NAME, title="Ship check", version=version)
    (folder / "app.json").write_text(json.dumps(manifest, indent=2) + "\n", "utf-8")
    return folder


async def listed(lamp: Lamp) -> dict | None:
    return next((a for a in await lamp.apps() if a.get("name") == NAME), None)


async def run_checks(real: Lamp, virtual: Lamp | None, *, gap: float = PUSH_GAP_S, wait_s: float = 30.0) -> list[Row]:
    rows: list[Row] = []
    last_push = float("-inf")

    async def step(name: str, body, pre=None) -> bool:
        if pre:
            await pre()  # the lamp's 10 s gap between pushes is waited out before the clock starts
        t0 = time.monotonic()
        try:
            note = await body()
            rows.append(say(Row(name, "PASS", time.monotonic() - t0, note or "")))
            return True
        except Fail as why:
            rows.append(say(Row(name, "FAIL", time.monotonic() - t0, str(why))))
        except Skip as why:
            rows.append(say(Row(name, "SKIP", time.monotonic() - t0, str(why))))
            return True
        except LampError as refused:
            hint = f" ({refused.what_to_do})" if refused.what_to_do else ""
            rows.append(say(Row(name, "FAIL", time.monotonic() - t0, f"{refused}{hint}")))
        except Exception as failed:  # a missing file, a lost connection: say it, go on to the cleanup
            rows.append(say(Row(name, "FAIL", time.monotonic() - t0, f"{type(failed).__name__}: {failed}")))
        return False

    async def pace() -> None:
        wait = last_push + gap - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)

    async def push(folder: pathlib.Path) -> dict:
        nonlocal last_push
        await pace()  # already waited when the step asked for it; costs nothing then
        last_push = time.monotonic()
        return await real.push_app(folder)

    async def hello() -> str:
        build = f"build {real.build}" if real.build else "build not reported"
        text = f"{real.info.get('id')}: {build}; grants {', '.join(real.grants)}"
        if "skills" not in real.grants:
            raise Fail(f"{text}. This pairing lacks `skills`: ask the owner to tick \"can put skills on the lamp that run on their own\" for this computer, then pair again")
        try:
            await real.apps()
        except LampError as why:
            raise Fail(f"{text}. Apps are off or not on this lamp ({why.why}): the owner turns on developer access, or this lamp's build has no apps helper")
        return text

    if not await step("hello", hello):
        return rows  # nothing below can work

    async def greeter() -> str:
        if virtual is None:
            raise Skip("no virtual lamp paired here (scripts/lamp.sh, then pair it): the fake lamp test covers it")
        import importlib.util

        spec = importlib.util.spec_from_file_location("greeter_app", GREETER / "src/greeter/app.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        await module.run(virtual, stay=False)
        return f"attached to {virtual.info.get('id')}: it nods and warms the light when a person arrives (scripts/lamp.sh sim people 1)"

    await step("greeter", greeter)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        v1 = test_copy(tmp / "v1", "1.0.0")
        v2 = test_copy(tmp / "v2", "1.0.1")

        async def do_check() -> str:
            report = check(v1)
            if report.errors:
                raise Fail("; ".join(report.errors))
            return f"{NAME} 1.0.0 is an app (format 2)"

        async def do_pack() -> str:
            package = pack(v1)
            return f"{len(package.data)} bytes, unsigned (the Store signs at approval)"

        async def do_push() -> str:
            reply = await push(v1)
            deadline = time.monotonic() + wait_s
            while time.monotonic() < deadline:
                app = await listed(real)
                if app and not app.get("stopped"):
                    return f"pushed, running ({reply.get('version')}); the lamp says its line aloud"
                await asyncio.sleep(1)
            raise Fail("pushed, but the lamp does not list it running within 30 s")

        async def do_list() -> str:
            app = await listed(real)
            if not app or app.get("stopped"):
                raise Fail(f"{NAME} is not listed running: {app}")
            return f"{app['name']} {app['version']} running, grants {', '.join(app['grants'])}"

        async def do_update() -> str:
            await push(v2)
            app = await listed(real)
            if not app or app.get("version") != "1.0.1":
                raise Fail(f"after the update the list says {app and app.get('version')}, not 1.0.1")
            return "1.0.1 replaced 1.0.0 (one version kept)"

        async def do_remove() -> str:
            await real.remove_app(NAME)
            if await listed(real):
                raise Fail(f"{NAME} is still listed after remove")
            return "removed; not in the list"

        async def do_nogrant() -> str:
            missing = next((g for g in (*COMMON, *GRANTS) if g in GRANTS and g not in real.grants and g != "agent"), None)
            if missing is None:
                raise Skip("this pairing holds every grant: nothing to be refused")
            folder = test_copy(tmp / "g", "1.0.0")
            manifest = json.loads((folder / "app.json").read_text("utf-8"))
            manifest["grants"] = [*manifest["grants"], missing]
            (folder / "app.json").write_text(json.dumps(manifest, indent=2), "utf-8")
            try:
                await real.push_app(folder)
            except LampError as refused:
                return f"asked `{missing}`, refused before install: {refused}"
            await real.remove_app(NAME)
            raise Fail(f"an app asking `{missing}` was installed: the lamp should have refused")

        try:
            ok = await step("check", do_check) and await step("pack", do_pack)
            ok = ok and await step("push", do_push)
            ok = ok and await step("list", do_list)
            ok = ok and await step("update", do_update, pace)
            ok = ok and await step("remove", do_remove)
            await step("no-grant", do_nogrant)
        finally:
            try:
                if await listed(real):
                    await real.remove_app(NAME)
                    print(f"cleanup    done  the throw-away {NAME} app was still there and is removed", flush=True)
            except Exception as failed:
                print(f"cleanup    FAIL  could not remove {NAME}: {failed}: remove it with `lamp app remove {NAME}`", flush=True)
    return rows


class Skip(Exception):
    pass


class Fail(Exception):
    pass


def summary(rows: list[Row]) -> int:
    print()
    print(f"{'step':<10} {'result':<6} {'seconds':>8}")
    for row in rows:
        print(f"{row.step:<10} {row.result:<6} {row.seconds:8.2f}")
    failed = [r.step for r in rows if r.result == "FAIL"]
    passed = sum(r.result == "PASS" for r in rows)
    print(f"\n{'FAIL' if failed else 'PASS'}: {passed} passed, {sum(r.result == 'SKIP' for r in rows)} skipped"
          + (f", failed: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


def pick(pairings: dict, wanted: str | None) -> tuple[str | None, str | None]:
    """(real lamp id, virtual lamp id) from the pairings in this folder."""
    virtual = next((i for i, p in pairings.items() if p.host in LOCAL), None)
    others = [i for i, p in pairings.items() if p.host not in LOCAL]
    if wanted:
        wanted = wanted.strip().lower()
        found = [i for i, p in pairings.items()
                 if wanted in (i.lower(), p.host.lower()) or p.host.lower().split(".")[0] == wanted.split(".")[0]]
        return (found[0] if found else None), virtual
    return (others[0] if len(others) == 1 else None), virtual


async def main(argv: list[str]) -> int:
    wanted = argv[0] if argv else None
    pairings = Keyring().pairings()
    real_id, virtual_id = pick(pairings, wanted)
    if virtual_id == real_id:
        virtual_id = None  # the lamp asked for is on this computer (a fake or virtual lamp used as the target)
    if real_id is None:
        print(f"no pairing here for {wanted or 'a real lamp'}. Paired: {', '.join(f'{i} ({p.host})' for i, p in pairings.items()) or 'none'}.")
        print("Pair it first with a code from the owner's app, typed by the person (grants body, light, look, skills): scripts/pair-lamp.sh <host>")
        return 2
    print(f"real lamp {real_id}; virtual lamp {virtual_id or 'none paired here'}; one throw-away app `{NAME}`\n")
    try:
        real = await Lamp.connect(real_id)
    except Exception as failed:
        print(f"cannot reach {real_id}: {failed}. Is it on and on the same Wi-Fi as this computer? `.venv/bin/lamp find` lists lamps here.")
        return 2
    virtual = None
    if virtual_id:
        try:
            virtual = await Lamp.connect(virtual_id)
        except Exception:
            print(f"note: the virtual lamp {virtual_id} did not answer: is `scripts/lamp.sh` running? (the greeter step is skipped)")
    try:
        return summary(await run_checks(real, virtual))
    finally:
        await real.__aexit__(None, None, None)
        if virtual:
            await virtual.__aexit__(None, None, None)


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))

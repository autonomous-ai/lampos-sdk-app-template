"""scripts/lamp.sh: the launcher run from the template's folder. A .env key is stored at every start (unchanged = nothing, changed = stored
again), the launcher's own LAMPOS_* names found in .env are passed as environment, and nothing else from .env (never the key) is. The launcher
and docker are stubs: no Docker, no key, no network."""
import os
import shutil
import stat
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = "relay-test-key-0123456789abcdef"


def sandbox(tmp_path):
    top = tmp_path / "t"
    (top / "scripts").mkdir(parents=True)
    for name in ("lamp.sh", "key-from-env.sh"):
        shutil.copy(ROOT / "scripts" / name, top / "scripts" / name)
    (top / ".venv" / "bin").mkdir(parents=True)
    (top / ".venv" / "bin" / "lamp").write_text("#!/bin/sh\n")
    (top / ".venv" / "bin" / "lamp").chmod(0o755)
    tools = top / ".vendor" / "lampOS" / "lampOS" / "tools"
    tools.mkdir(parents=True)
    log = tmp_path / "log"
    launcher = tools / "virtual-lamp-docker.sh"
    launcher.write_text(
        "#!/bin/sh\n"
        f'echo "ARGS $* | PAGE=$LAMPOS_PAGE_PORT NAME=$LAMPOS_VIRTUAL_NAME DOOR=$LAMPOS_DOOR_PORT" >> {log}\n'
        f'env | grep -c "{KEY}" >> {log}.leak || true\n'
        'case "$*" in *"keys set relay"*) cat >/dev/null; : > "$LAMPOS_VIRTUAL_HOME/keys/voice-keys.toml";; esac\n'
    )
    launcher.chmod(launcher.stat().st_mode | stat.S_IEXEC)
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    docker = bin_ / "docker"
    docker.write_text("#!/bin/sh\nexit 0\n")
    docker.chmod(0o755)
    home = tmp_path / "home"
    (home / "keys").mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("LAMPOS_")}
    env.update(PATH=f"{bin_}:{os.environ['PATH']}", LAMPOS_VIRTUAL_HOME=str(home))
    return top, log, env


def lamp(top, env, *args):
    return subprocess.run(["bash", str(top / "scripts" / "lamp.sh"), *args], cwd=top, env=env, capture_output=True, text=True)


def test_start_edit_the_key_start_again_replaces_it(tmp_path):
    top, log, env = sandbox(tmp_path)
    (top / ".env").write_text(f"RELAY_KEY={KEY}\n")
    first = lamp(top, env, "--body", "mujoco")
    assert first.returncode == 0, first.stderr
    calls = log.read_text()
    assert "ARGS keys set relay --stdin" in calls and "ARGS --body mujoco" in calls
    log.unlink()
    assert lamp(top, env, "--body", "mujoco").returncode == 0
    assert "keys set relay" not in log.read_text()  # unchanged: nothing stored again
    log.unlink()
    (top / ".env").write_text(f"RELAY_KEY={KEY}-edited\n")
    assert lamp(top, env, "--body", "mujoco").returncode == 0
    assert "ARGS keys set relay --stdin" in log.read_text()  # changed: stored again


def test_launcher_settings_in_env_move_the_page_and_the_key_is_never_passed_on(tmp_path):
    top, log, env = sandbox(tmp_path)
    (top / ".env").write_text(f"RELAY_KEY={KEY}\nLAMPOS_PAGE_PORT=9001\nLAMPOS_VIRTUAL_NAME=\"my lamp two\"\nLAMPOS_DOOR_PORT='7800'\nLAMPOS_HOME=/elsewhere\nOTHER=x\n")
    done = lamp(top, env, "--body", "mujoco")
    assert done.returncode == 0, done.stderr
    assert "PAGE=9001" in log.read_text() and "DOOR=7800" in log.read_text()
    assert "NAME= " in log.read_text().replace("NAME=\n", "NAME= ")  # the name with a space is refused, not passed
    assert "odd characters" in done.stderr and "LAMPOS_VIRTUAL_NAME" in done.stderr
    assert (top / ".env").read_text().count("RELAY_KEY=") == 1
    leaks = Path(str(log) + ".leak")
    assert not leaks.exists() or all(line.strip() == "0" for line in leaks.read_text().split())  # the key is in no launcher environment


def test_a_name_already_set_in_the_shell_wins_and_keys_set_skips_env(tmp_path):
    top, log, env = sandbox(tmp_path)
    (top / ".env").write_text(f"RELAY_KEY={KEY}\nLAMPOS_PAGE_PORT=9001\n")
    done = lamp(top, {**env, "LAMPOS_PAGE_PORT": "9100"}, "--body", "mujoco")
    assert "PAGE=9100" in log.read_text()
    log.unlink()
    (top / ".env").write_text(f"RELAY_KEY={KEY}-other\n")
    assert lamp(top, env, "keys", "set", "relay").returncode == 0
    assert log.read_text().count("ARGS") == 1 and "ARGS keys set relay |" in log.read_text()  # the hidden prompt only: .env's key not used


def test_a_first_run_runs_setup_and_a_missing_image_is_built(tmp_path):
    top, log, env = sandbox(tmp_path)
    shutil.rmtree(top / ".venv")
    setup = top / "scripts" / "setup.sh"
    setup.write_text(f'#!/bin/sh\necho SETUP >> {log}\nmkdir -p .venv/bin && printf "#!/bin/sh\\n" > .venv/bin/lamp && chmod +x .venv/bin/lamp\n')
    setup.chmod(0o755)
    (tmp_path / "bin" / "docker").write_text("#!/bin/sh\n[ \"$1 $2\" = \"image inspect\" ] && exit 1\nexit 0\n")  # no image yet
    done = lamp(top, env)  # no arguments: start the lamp
    assert done.returncode == 0, done.stderr
    calls = log.read_text()
    assert calls.index("SETUP") < calls.index("ARGS --build --body mujoco")  # set up first, then build + start with the default body
    assert "building it (about 25 minutes" in done.stderr


def test_a_relay_key_in_the_environment_works_without_an_env_file_and_other_commands_skip_the_start_steps(tmp_path):
    top, log, env = sandbox(tmp_path)
    assert lamp(top, {**env, "RELAY_KEY": KEY}, "--body", "mujoco").returncode == 0
    assert "ARGS keys set relay --stdin" in log.read_text() and not (top / ".env").exists()
    leaks = Path(str(log) + ".leak")
    assert all(line.strip() == "0" for line in leaks.read_text().split())  # not in the launcher's environment
    log.unlink()
    assert lamp(top, {**env, "RELAY_KEY": KEY}, "pair", "--name", "x").returncode == 0
    assert log.read_text().count("ARGS") == 1 and "ARGS pair --name x" in log.read_text()  # no key step, no build for pair

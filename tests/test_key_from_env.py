"""scripts/key-from-env.sh: the key goes through a pipe to the launcher's `keys set relay --stdin`, the .env is only read (never changed or deleted), a re-run with the same key stays quiet, and a
command-looking key or a failed store leaves .env alone. The launcher and docker are stubs: no Docker, no key, no network."""
import os
import shutil
import stat
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = "relay-test-key-0123456789abcdef"


def sandbox(tmp_path, accept=True):
    top = tmp_path / "t"
    (top / "scripts").mkdir(parents=True)
    shutil.copy(ROOT / "scripts" / "key-from-env.sh", top / "scripts" / "key-from-env.sh")
    tools = top / ".vendor" / "lampOS" / "lampOS" / "tools"
    tools.mkdir(parents=True)
    log = tmp_path / "log"
    launcher = tools / "virtual-lamp-docker.sh"
    launcher.write_text(f'#!/bin/sh\necho "ARGS $*" >> {log}\ncat >> {log}.stdin\n[ {1 if accept else 0} = 1 ] && : > "$LAMPOS_VIRTUAL_HOME/keys/voice-keys.toml"\n')
    launcher.chmod(launcher.stat().st_mode | stat.S_IEXEC)
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    docker = bin_ / "docker"
    docker.write_text("#!/bin/sh\nexit 0\n")  # `image inspect` succeeds: no build
    docker.chmod(0o755)
    home = tmp_path / "home"
    (home / "keys").mkdir(parents=True)
    return top, log, {**os.environ, "PATH": f"{bin_}:{os.environ['PATH']}", "LAMPOS_VIRTUAL_HOME": str(home)}


def run(top, env):
    return subprocess.run(["bash", str(top / "scripts" / "key-from-env.sh")], cwd=top, env=env, capture_output=True, text=True)


def test_the_key_goes_in_by_a_pipe_and_env_is_left_untouched(tmp_path):
    top, log, env = sandbox(tmp_path)
    text = f"NAME=a participant\nRELAY_KEY={KEY}\nOTHER=kept\n"
    (top / ".env").write_text(text)
    done = run(top, env)
    assert done.returncode == 0, done.stderr
    assert (top / ".env").read_text() == text  # not changed, not deleted
    assert "untouched" in done.stdout and KEY not in done.stdout + done.stderr
    assert "ARGS keys set relay --stdin" in log.read_text() and KEY not in log.read_text()  # not on the command line
    assert (Path(str(log) + ".stdin")).read_text().strip() == KEY
    marker = Path(env["LAMPOS_VIRTUAL_HOME"]) / "keys" / ".relay-from-env.sha256"
    assert stat.S_IMODE(marker.stat().st_mode) == 0o600 and KEY not in marker.read_text()


def test_a_rerun_with_the_same_key_is_quiet_and_a_changed_key_is_stored_again(tmp_path):
    top, log, env = sandbox(tmp_path)
    (top / ".env").write_text(f"RELAY_KEY={KEY}\n")
    assert run(top, env).returncode == 0
    log.unlink()
    again = run(top, env)
    assert again.returncode == 0 and again.stdout == "" and again.stderr == "" and not log.exists()
    (top / ".env").write_text(f"RELAY_KEY={KEY}-changed\n")
    assert run(top, env).returncode == 0 and "ARGS keys set relay --stdin" in log.read_text()


def test_a_key_that_looks_like_a_command_is_refused_and_env_stays(tmp_path):
    top, log, env = sandbox(tmp_path)
    for bad in ["tools/virtual-lamp-docker.sh keys set relay", "--stdin", "two words"]:
        (top / ".env").write_text(f"RELAY_KEY={bad}\n")
        done = run(top, env)
        assert done.returncode == 2 and "not a key" in done.stderr
        assert (top / ".env").read_text() == f"RELAY_KEY={bad}\n"
    assert not log.exists()  # the launcher was never called


def test_a_refused_store_keeps_env_and_never_prints_the_key(tmp_path):
    top, log, env = sandbox(tmp_path, accept=False)
    (top / ".env").write_text(f"RELAY_KEY={KEY}\n")
    done = run(top, env)
    assert done.returncode == 1 and (top / ".env").exists()
    assert KEY not in done.stdout + done.stderr


def test_no_env_or_an_empty_key_does_nothing(tmp_path):
    top, log, env = sandbox(tmp_path)
    assert run(top, env).returncode == 0
    (top / ".env").write_text("RELAY_KEY=\n")
    done = run(top, env)
    assert done.returncode == 0 and "no RELAY_KEY" in done.stderr and (top / ".env").exists() and not log.exists()

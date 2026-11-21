"""Background auto-sync of this project with GitHub (same idea as the vault daemon).

* every 2 s: local changes? -> 5 s after the last change: commit + pull (merge) + push
* every 2 min: pull from GitHub
* one instance per machine (localhost port as a mutex); started at logon by the
  Startup-folder watchdog that setup.bat installs. Runs windowless (pythonw).
* keeps the study reminder (tools/reminder.py) running
* exits when its own code changes after a pull; the watchdog restarts it with the new code

Log: tools/autosync.log (not synced).
"""
import socket
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "tools" / "autosync.log"
PORT = 47613              # single-instance mutex
REMINDER_PORT = 47614     # tools/reminder.py holds this one
SELF = Path(__file__).resolve()
CHECK, DEBOUNCE, PULL_EVERY = 2, 5, 120
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def log(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n"
    try:
        if LOG.exists() and LOG.stat().st_size > 512_000:
            LOG.write_text(LOG.read_text(encoding="utf-8")[-200_000:], encoding="utf-8")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line)
    except OSError:
        pass


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
    return r.returncode, (r.stdout + r.stderr).strip()


def dirty():
    code, out = git("status", "--porcelain")
    return code == 0 and bool(out)


def pull():
    code, out = git("pull", "--no-rebase", "--no-edit", "origin", "main")
    if code != 0:
        if "CONFLICT" in out:
            git("merge", "--abort")
            log("CONFLICT on pull — merge aborted, local copy kept; resolve manually: " + out[-300:])
        else:
            log("pull failed: " + out[-300:])
    elif "Already up to date" not in out:
        log("pulled: " + out.splitlines()[-1] if out else "pulled")


def commit_and_push():
    git("add", "-A")
    code, out = git("commit", "-m", f"autosync: {socket.gethostname()} {datetime.now():%Y-%m-%d %H:%M}")
    if code != 0 and "nothing to commit" not in out:
        log("commit failed: " + out[-300:])
        return
    pull()
    code, out = git("push", "origin", "HEAD:main")
    log("pushed" if code == 0 else "push failed: " + out[-300:])


def ensure_reminder():
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", REMINDER_PORT))
    except OSError:
        return  # running
    finally:
        s.close()
    pyw = Path(sys.executable).with_name("pythonw.exe")
    subprocess.Popen([str(pyw if pyw.exists() else sys.executable), str(ROOT / "tools" / "reminder.py")],
                     cwd=ROOT, creationflags=NO_WINDOW | getattr(subprocess, "DETACHED_PROCESS", 0))
    log("reminder started")


def main():
    try:
        mutex = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        mutex.bind(("127.0.0.1", PORT))
    except OSError:
        return  # already running on this machine
    log("started")
    code_stamp = SELF.stat().st_mtime
    pull()
    if dirty():
        commit_and_push()
    ensure_reminder()
    last_change, last_pull = None, time.time()
    while True:
        time.sleep(CHECK)
        try:
            if dirty():
                last_change = last_change or time.time()
                if time.time() - last_change >= DEBOUNCE:
                    commit_and_push()
                    last_change = None
            else:
                last_change = None
            if time.time() - last_pull >= PULL_EVERY:
                pull()
                last_pull = time.time()
                ensure_reminder()
            if SELF.stat().st_mtime != code_stamp:
                log("code updated - restarting")
                return
        except Exception as e:  # never die; the watchdog would restart us anyway
            log(f"error: {e}")


if __name__ == "__main__":
    sys.exit(main())

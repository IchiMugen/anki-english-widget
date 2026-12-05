"""Background auto-sync of this project with GitHub (same idea as the vault daemon).

* every 2 s: local changes? -> 5 s after the last change: commit + pull (merge) + push
* every 2 min: pull from GitHub
* one instance per machine (localhost port as a mutex); started at logon by the
  Startup-folder watchdog that setup.bat installs. Runs windowless (pythonw).
* keeps the study reminder (tools/reminder.py) running
* exits when its own code changes after a pull; the watchdog restarts it with the new code
* sibling projects: every other git folder next to this one (<drive>:/Anki/Romanian, /Korean, ...) is kept
  in sync too, every 2 min: pull (fast-forward only); on the maintainer's computers (`git config etrainer.owner 1`
  in that folder) local changes are committed and pushed first
* history rewrite guard: if GitHub's history was rewritten (docs/git-history-cleanup.md) and this copy
  still holds the removed commits, it never merges them back - it switches to the new history instead

Log: tools/autosync.log (not synced).
"""
import os
import re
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


def git(*args, cwd=ROOT):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
    return r.returncode, (r.stdout + r.stderr).strip()


def dirty():
    code, out = git("status", "--porcelain")
    return code == 0 and bool(out)


# commits removed from GitHub by the history rewrite of 2026-11-27 (TED corpus, docs/git-history-cleanup.md)
REMOVED = ("4437369bc22aff81ea77583640c8d49e4ed7bc2a", "0a3098964edb6830d4f8a2d691450c92a258677c")


def has(commit, ref):
    return git("merge-base", "--is-ancestor", commit, ref)[0] == 0


def history_rewritten():
    """GitHub no longer has the removed commits but this copy does -> switch to GitHub's history.
    A merge here would push the removed files back. Local work that GitHub lacks is kept on a branch."""
    before = git("rev-parse", "origin/main")[1]
    if git("fetch", "origin", "main")[0] != 0:
        return False
    if not any(has(c, "HEAD") and not has(c, "origin/main") for c in REMOVED):
        return False
    if dirty():
        git("add", "-A")
        git("commit", "-m", f"autosync: {socket.gethostname()} before history switch")
        if dirty():   # could not save local edits -> change nothing, merge nothing (push is blocked too)
            log("history rewritten on GitHub, but local edits could not be committed - waiting; fix git and retry")
            return True
    # commits this copy never pushed = not in what it last saw on GitHub (old history)
    _, unpushed = git("log", "--oneline", f"{before}..HEAD")
    if unpushed:
        name = f"before-history-rewrite-{datetime.now():%Y%m%d-%H%M}"
        git("branch", "-f", name, "HEAD")
        log(f"history rewritten on GitHub; unpushed local commits kept on branch {name}: {unpushed[-300:]}")
    git("reset", "--hard", "origin/main")
    if not unpushed:
        git("reflog", "expire", "--expire=now", "--all")
        git("gc", "--prune=now", "--quiet")
    log("history rewritten on GitHub - switched to it (old commits not merged back)")
    return True


def pull():
    if history_rewritten():
        return
    code, out = git("pull", "--no-rebase", "--no-edit", "origin", "main")
    if code != 0:
        if "CONFLICT" in out:
            git("merge", "--abort")
            log("CONFLICT on pull — merge aborted, local copy kept; resolve manually: " + out[-300:])
        else:
            log("pull failed: " + out[-300:])
    elif "Already up to date" not in out:
        log("pulled: " + out.splitlines()[-1] if out else "pulled")


def is_owner():
    """Only the maintainer's computers commit and push. Everyone else who cloned the public repo just
    receives updates (pull) — no commits, no push, so no GitHub login window ever appears there.
    Owner = `git config etrainer.owner 1` (set by setup.bat for the maintainer) or a copy that still
    pushes to the old private repo IchiMugen/english-trainer."""
    if git("config", "--get", "etrainer.owner")[1].strip() == "1":
        return True
    return "IchiMugen/english-trainer" in git("remote", "get-url", "--push", "--all", "origin")[1]


def commit_and_push():
    if not is_owner():
        return
    git("add", "-A")
    code, out = git("commit", "-m", f"autosync: {socket.gethostname()} {datetime.now():%Y-%m-%d %H:%M}")
    if code != 0 and "nothing to commit" not in out:
        log("commit failed: " + out[-300:])
        return
    pull()
    if any(has(c, "HEAD") for c in REMOVED):
        log("push skipped: local history still has commits removed from GitHub")
        return
    code, out = git("push", "origin", "HEAD:main")
    log("pushed" if code == 0 else "push failed: " + out[-300:])


# only our own language projects next to this folder; never someone's other repos
SIBLING_URL = re.compile(r"^https://github\.com/IchiMugen/[a-z]+-trainer(\.git)?$")
# no repo-defined hooks / fsmonitor commands run from these folders
SAFE = ("-c", "core.fsmonitor=false", "-c", "core.hooksPath=" + os.devnull)


def siblings():
    out = []
    for p in sorted(ROOT.parent.iterdir()):
        if p == ROOT or not (p / ".git").is_dir():
            continue
        url = git(*SAFE, "config", "--get", "remote.origin.url", cwd=p)[1].strip()
        if SIBLING_URL.match(url):
            out.append(p)
    return out


def sync_sibling(repo: Path):
    name = repo.name
    owner = git(*SAFE, "config", "--get", "etrainer.owner", cwd=repo)[1].strip() == "1"
    if git(*SAFE, "status", "--porcelain", cwd=repo)[1]:
        if not owner:
            return  # someone's local edits: leave them alone (a pull could conflict)
        git(*SAFE, "add", "-A", cwd=repo)
        code, out = git(*SAFE, "commit", "-m", f"autosync: {socket.gethostname()} {datetime.now():%Y-%m-%d %H:%M}", cwd=repo)
        if code != 0:
            log(f"{name}: commit failed: " + out[-300:])
            return
    if git(*SAFE, "fetch", "-q", "origin", cwd=repo)[0] != 0:
        return
    branch = git(*SAFE, "rev-parse", "--abbrev-ref", "HEAD", cwd=repo)[1].strip()
    code, out = git(*SAFE, "merge", "--ff-only", f"origin/{branch}", cwd=repo)
    if code != 0:
        if not owner:
            log(f"{name}: pull failed (not fast-forward): " + out[-200:])
            return
        code, out = git(*SAFE, "pull", "--no-rebase", "--no-edit", "origin", branch, cwd=repo)
        if code != 0:
            git(*SAFE, "merge", "--abort", cwd=repo)
            log(f"{name}: CONFLICT on pull - merge aborted, resolve manually: " + out[-300:])
            return
    elif "Already up to date" not in out:
        log(f"{name}: pulled")
    if owner and git(*SAFE, "log", "--oneline", f"origin/{branch}..HEAD", cwd=repo)[1]:
        code, out = git(*SAFE, "push", "origin", f"HEAD:{branch}", cwd=repo)
        log(f"{name}: pushed" if code == 0 else f"{name}: push failed: " + out[-300:])
    build_sibling(repo)


def build_self():
    """words.csv / templates changed (a new commit) -> check + build dist/English_Trainer.apkg; the add-on
    applies it inside Anki (lang_update.py). Once per commit (dist/.built_head)."""
    head = git("rev-parse", "HEAD")[1].strip()
    stamp = ROOT / "dist" / ".built_head"
    if stamp.exists() and stamp.read_text(encoding="utf-8").strip() == head:
        return
    py = Path(sys.executable).with_name("python.exe")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([str(py), str(ROOT / "tools" / "update.py"), "--dry-run"], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", creationflags=NO_WINDOW, env=env, timeout=3600)
    stamp.parent.mkdir(exist_ok=True)
    stamp.write_text(head, encoding="utf-8")       # not again and again for the same commit
    log("English: built" if r.returncode == 0 else "English: build failed: " + (r.stdout + r.stderr)[-300:])


def build_sibling(repo: Path):
    """New lessons arrived -> build the deck (dist/*.apkg); the add-on applies it inside Anki (lang_update.py).
    Built once per commit (dist/.built_head). Voices need the internet; a failed build is retried next commit."""
    name = repo.name
    script = repo / "build_lessons.py"
    if not script.exists():
        return
    head = git(*SAFE, "rev-parse", "HEAD", cwd=repo)[1].strip()
    stamp = repo / "dist" / ".built_head"
    if stamp.exists() and stamp.read_text(encoding="utf-8").strip() == head:
        return
    py = repo / ".venv" / "Scripts" / "python.exe"
    if not py.exists():
        py = Path(sys.executable).with_name("python.exe")   # this project's environment has genanki + edge-tts
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([str(py), str(script)], cwd=repo, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", creationflags=NO_WINDOW, env=env, timeout=3600)
    if r.returncode == 0:
        stamp.parent.mkdir(exist_ok=True)
        stamp.write_text(head, encoding="utf-8")
        log(f"{name}: built - " + (r.stdout.strip().splitlines() or [""])[-1])
    else:
        stamp.parent.mkdir(exist_ok=True)
        stamp.write_text(head, encoding="utf-8")   # not again and again for the same commit
        log(f"{name}: build failed: " + (r.stdout + r.stderr)[-300:])


def sync_siblings():
    for repo in siblings():
        try:
            sync_sibling(repo)
        except Exception as e:
            log(f"{repo.name}: error: {e}")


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
    sync_siblings()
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
                build_self()
                sync_siblings()
                last_pull = time.time()
                ensure_reminder()
            if SELF.stat().st_mtime != code_stamp:
                log("code updated - restarting")
                return
        except Exception as e:  # never die; the watchdog would restart us anyway
            log(f"error: {e}")


if __name__ == "__main__":
    sys.exit(main())

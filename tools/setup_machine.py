"""One-time setup of English Trainer on a computer (run by setup.bat; safe to re-run).

1. Python environment .venv + packages (requirements.txt)
2. Offline Piper voices into voices/ (downloaded once from the Piper voice repository)
3. Anki add-on: %APPDATA%/Anki2/addons21/english_trainer_tts -> junction to this repo,
   so add-on updates arrive with the project sync (keeps the existing audio cache)
4. Auto-sync with GitHub: watchdog in the Startup folder + started right away

Anki must be closed for step 3 (otherwise it is skipped with a message).
"""
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"
VENV_PYW = ROOT / ".venv" / "Scripts" / "pythonw.exe"
VOICES = ["en_US-lessac-high", "en_US-ryan-high", "en_GB-cori-high"]
ADDON_SRC = ROOT / "anki-addon" / "english_trainer_tts"
ADDON_DST = Path(os.environ["APPDATA"]) / "Anki2" / "addons21" / "english_trainer_tts"
STARTUP = Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
VBS = STARTUP / "EnglishTrainerAutoSync.vbs"
SYNC_PORT = 47613


def step(title):
    print(f"\n=== {title} ===", flush=True)


def anki_running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq anki.exe"], capture_output=True, text=True).stdout
    return "anki.exe" in out.lower()


def is_junction(p: Path):
    try:
        return p.is_junction() or p.is_symlink()
    except AttributeError:  # Python < 3.12
        return p.is_symlink()


def setup_venv():
    step("Python-окружение")
    if not VENV_PY.exists():
        subprocess.check_call([sys.executable, "-m", "venv", str(ROOT / ".venv")])
    subprocess.check_call([str(VENV_PY), "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                           "-r", str(ROOT / "requirements.txt")])
    print("ok:", VENV_PY)


def setup_voices():
    step("Голоса Piper")
    (ROOT / "voices").mkdir(exist_ok=True)
    missing = [v for v in VOICES if not (ROOT / "voices" / f"{v}.onnx").exists()]
    if missing:
        subprocess.check_call([str(VENV_PY), "-m", "piper.download_voices", "--download-dir",
                               str(ROOT / "voices"), *missing])
    print("ok:", ", ".join(VOICES))


def remove_legacy_addon():
    """The old public installer (install.cmd / .ankiaddon, before 2026-12-01) put the widget into
    addons21/english_widget. Two copies would both run, so the old one is moved out (not deleted)."""
    legacy = ADDON_DST.parent / "english_widget"
    if not legacy.exists() or is_junction(legacy):
        return
    if anki_running():
        print("Найдено старое дополнение english_widget, но Anki открыт. Закрой Anki и запусти setup.bat ещё раз.")
        return
    dest = ROOT / "backups" / "old-addon-english_widget"
    dest.parent.mkdir(exist_ok=True)
    if dest.exists():
        shutil.rmtree(dest)
    shutil.move(str(legacy), str(dest))
    print("старое дополнение english_widget убрано из Anki (копия:", dest, ")")


def setup_addon():
    step("Дополнение Anki")
    remove_legacy_addon()
    if is_junction(ADDON_DST) and Path(os.path.realpath(ADDON_DST)) == ADDON_SRC.resolve():
        print("ok: уже подключено к проекту")
        return
    if anki_running():
        print("Anki открыт — дополнение не подключено. Закрой Anki и запусти setup.bat ещё раз.")
        return
    ADDON_DST.parent.mkdir(parents=True, exist_ok=True)
    if ADDON_DST.exists() or is_junction(ADDON_DST):
        if is_junction(ADDON_DST):
            os.rmdir(ADDON_DST)  # removes the link only
        else:
            # old copied install: keep the generated audio, drop the copy
            old_cache = ADDON_DST / "user_files"
            if old_cache.exists() and not (ADDON_SRC / "user_files").exists():
                shutil.move(str(old_cache), str(ADDON_SRC / "user_files"))
            shutil.rmtree(ADDON_DST)
    subprocess.check_call(["cmd", "/c", "mklink", "/J", str(ADDON_DST), str(ADDON_SRC)],
                          stdout=subprocess.DEVNULL)
    print("ok:", ADDON_DST, "->", ADDON_SRC)


def setup_git_identity():
    """Commits are made by the auto-sync daemon on the maintainer's computers (git config etrainer.owner 1)."""
    owner = subprocess.run(["git", "config", "--get", "etrainer.owner"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if owner != "1":
        print("обновления будут приходить сами (только скачивание, без отправки)")
        return
    have = subprocess.run(["git", "config", "user.email"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if not have:
        subprocess.check_call(["git", "config", "user.name", "IchiMugen"], cwd=ROOT)
        subprocess.check_call(["git", "config", "user.email", "192695970+IchiMugen@users.noreply.github.com"], cwd=ROOT)


def setup_autosync():
    step("Автосинхронизация с GitHub")
    setup_git_identity()
    vbs = (
        'Set sh = CreateObject("WScript.Shell")\r\n'
        "Do\r\n"
        f'  sh.Run """{VENV_PYW}"" ""{ROOT / "tools" / "autosync.py"}""", 0, True\r\n'
        "  WScript.Sleep 15000\r\n"
        "Loop\r\n"
    )
    STARTUP.mkdir(parents=True, exist_ok=True)
    VBS.write_text(vbs, encoding="utf-8")
    if not _port_busy():
        subprocess.Popen(["wscript.exe", str(VBS)], creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))
        print("ok: запущена и будет стартовать при входе в Windows")
    else:
        print("ok: уже работает; автозапуск при входе в Windows настроен")


def _port_busy():
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", SYNC_PORT))
        return False
    except OSError:
        return True
    finally:
        s.close()


def main():
    setup_venv()
    setup_voices()
    setup_addon()
    setup_autosync()
    print("\nГотово. Открой Anki — голос и статистика подключены, проект синхронизируется сам.")


if __name__ == "__main__":
    main()

"""Single command behind update.bat: check words -> build the deck -> apply to Anki.

All logic and all Russian text live here, so update.bat can stay pure ASCII
(cmd.exe misreads non-ASCII batch files, especially after `chcp`).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEPS = [
    ("Проверка слов", ["tests/check_deck.py"]),
    ("Только реальные примеры", ["tests/check_authentic.py"]),
    ("Сборка колоды", ["build.py"]),
    ("Применение к Anki", ["tools/apply_to_anki.py"]),
]


def main():
    steps = STEPS[:-1] if "--dry-run" in sys.argv else STEPS  # dry run: check + build only
    for title, args in steps:
        print(f"\n=== {title} ===", flush=True)
        code = subprocess.call([sys.executable, *args], cwd=ROOT)
        if code != 0:
            print(f"\nОстановлено на шаге «{title}» — коллекция Anki не изменялась.")
            return code
    if "--dry-run" in sys.argv:
        print("\nПроверка и сборка прошли (пробный запуск — к Anki не применялось).")
    else:
        print("\nГотово. Открой Anki и синхронизируй.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

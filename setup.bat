@echo off
rem English Trainer: one-time setup on this computer (safe to run again).
rem Needs Python 3.12+ on PATH. Close Anki first.
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" tools\setup_machine.py
) else (
  python tools\setup_machine.py
)
pause

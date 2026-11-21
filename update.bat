@echo off
rem English Trainer: check words, build the deck, apply to Anki (Anki must be closed).
cd /d "%~dp0"
".venv\Scripts\python.exe" tools\update.py %*
pause

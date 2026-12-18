@echo off
REM Refresh JobHunt-Vault\Tracker.md after you change job statuses (no network).
cd /d "%~dp0"
call ".venv\Scripts\activate.bat"
python -m src.tracker
pause

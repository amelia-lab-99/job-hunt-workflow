@echo off
REM ===  Job Hunt Wizard - weekly/manual run  ===
REM Double-click to run now, or point Windows Task Scheduler at this file.
cd /d "%~dp0"
call ".venv\Scripts\activate.bat"
python -m src.main %*
echo.
echo Done. Open JobHunt-Vault\Dashboards\Home.md in Obsidian.
REM Keep window open only when double-clicked (not when scheduled).
if "%~1"=="" pause

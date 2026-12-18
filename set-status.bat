@echo off
REM Set a job status from the terminal and refresh boards.
REM Usage:  set-status.bat ABC-08 applied
cd /d "%~dp0"
call ".venv\Scripts\activate.bat"
python -m src.setstatus %1 %2

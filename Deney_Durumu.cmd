@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
".venv-research\Scripts\python.exe" -X utf8 -m scripts.transfer_status
pause
endlocal

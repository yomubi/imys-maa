@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PY=C:\Users\mo127\AppData\Local\Programs\Python\Python312\python.exe"
"%PY%" main.py snap %*
echo.
pause

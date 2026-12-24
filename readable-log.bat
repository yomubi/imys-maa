@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
set "LOG=%~1"
if "%LOG%"=="" set "LOG=D:\Games\MAATool\MFAAvalonia\v2.16.6\debug\maafw.log"
"C:\Users\mo127\AppData\Local\Programs\Python\Python312\python.exe" readable_log.py --log "%LOG%" --follow %2 %3
pause

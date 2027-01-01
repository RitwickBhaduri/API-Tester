@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py -3 api-tester.py) || (python api-tester.py)
if errorlevel 1 (
  echo Python 3 is needed. Install it from python.org, then open this file again.
  pause
)

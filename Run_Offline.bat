@echo off
setlocal
pushd "%~dp0"
py -3 -V >nul 2>&1
if errorlevel 1 goto try_python
py -3 chatbot.py
goto finish
:try_python
python -c "import sys; sys.exit(sys.version_info.major != 3)" >nul 2>&1
if errorlevel 1 goto missing
python chatbot.py
goto finish
:missing
echo Install Python 3 from https://www.python.org/downloads/windows/ and try again.
:finish
popd
pause

@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "STREAMLIT_BROWSER_GATHER_USAGE_STATS=false"
set "VENV_PY=donga\Scripts\python.exe"
if exist "%VENV_PY%" goto verify
if exist "donga" goto incompatible
echo [1/3] Creating the donga environment...
py -3.12 -c "import sys; sys.exit(sys.version_info[:2] != (3,12))" >nul 2>&1
if errorlevel 1 goto fallback
py -3.12 -m venv donga || goto failed
goto verify
:fallback
python -c "import sys; sys.exit(sys.version_info[:2] != (3,12))" >nul 2>&1
if errorlevel 1 goto missing
python -m venv donga || goto failed
:verify
"%VENV_PY%" -c "import sys; sys.exit(sys.prefix == sys.base_prefix or sys.version_info[:2] != (3,12))" || goto incompatible
echo [2/3] Checking dependencies...
"%VENV_PY%" -m pip install --disable-pip-version-check -r requirements.txt || goto failed
"%VENV_PY%" -m pip check || goto failed
"%VENV_PY%" -m unittest -q test_voicebot || goto failed
echo [3/3] Opening Daon. Keep this window open. Press Ctrl+C to stop.
"%VENV_PY%" -m streamlit run c2_voicebot.py --server.address localhost --server.headless false
if errorlevel 1 goto failed
popd
exit /b 0
:missing
echo Install Python 3.12 with the Python launcher from https://www.python.org/downloads/windows/
goto failed
:incompatible
echo Existing donga is incompatible. Extract the ZIP to a new folder and run again.
:failed
echo Startup failed. Check the messages above and your internet connection.
popd
pause
exit /b 1

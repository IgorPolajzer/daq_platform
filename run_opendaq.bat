@echo off
setlocal
cd /d "%~dp0"

rem First run: create the environment. The marker file means the install finished.
if not exist ".venv-cli\installed.ok" (
    echo First run: setting up Python packages, this takes a minute...
    py -3.14 -m venv .venv-cli
    if errorlevel 1 (
        echo.
        echo Python 3.14 is needed. Install it with:  py install 3.14
        echo or from https://www.python.org/downloads/ and run this again.
        pause
        exit /b 1
    )
    ".venv-cli\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements-cli.txt
    if errorlevel 1 (
        echo.
        echo Installing packages failed. Check the internet connection and run this again.
        pause
        exit /b 1
    )
    echo ok> ".venv-cli\installed.ok"
)

".venv-cli\Scripts\python.exe" run_opendaq.py %*
pause

@echo off
REM Git hook wrapper for Windows that ensures the virtual environment is activated
REM before running the commit message generator.

setlocal

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0
set SCRIPT_DIR=%SCRIPT_DIR:~0,-1%

REM Path to the virtual environment Python executable
set VENV_PYTHON=%SCRIPT_DIR%\venv\Scripts\python.exe

REM Check if virtual environment exists
if not exist "%VENV_PYTHON%" (
    echo Virtual environment not found. Please run setup.py first. >&2
    exit /b 1
)

REM Path to the main script
set MAIN_SCRIPT=%SCRIPT_DIR%\main.py

REM Run the main script with the virtual environment Python
"%VENV_PYTHON%" "%MAIN_SCRIPT%" %*

REM Exit with the same code as the Python script
exit /b %ERRORLEVEL%

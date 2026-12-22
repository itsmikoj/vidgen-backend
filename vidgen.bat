@echo off
setlocal
set "PYTHON_VERSION=3.13"
set "CLI=%~dp0scripts\cli.py"

call :find_python
if defined PY goto :run_cli
echo Python %PYTHON_VERSION% was not found. This project needs exactly that version.
where winget >nul 2>&1 || (echo Install Python %PYTHON_VERSION% manually and run this command again. & exit /b 1)
set "ANSWER="
set /p "ANSWER=Install Python %PYTHON_VERSION% now with winget? (y/n): "
if /i not "%ANSWER%"=="y" (echo Cancelled. Install Python %PYTHON_VERSION% manually and run this command again. & exit /b 1)
winget install -e --id Python.Python.3.13 --accept-package-agreements --accept-source-agreements || exit /b 1
call :find_python
if defined PY goto :run_cli
echo Python %PYTHON_VERSION% was installed but this terminal can't see it yet.
echo Close this terminal, open a new one and run this command again.
exit /b 1

:run_cli
%PY% "%CLI%" %*
exit /b %errorlevel%

:find_python
set "PY="
py -%PYTHON_VERSION% -c "import sys" >nul 2>&1 && set "PY=py -%PYTHON_VERSION%"
if defined PY exit /b 0
python -c "import sys; sys.exit(0 if sys.version_info[:2]==(3,13) else 1)" >nul 2>&1 && set "PY=python"
exit /b 0

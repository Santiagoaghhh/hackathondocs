@echo off
setlocal

set "PROJECT_DIR=%~dp0"
set "BUNDLED_PYTHON=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"

cd /d "%PROJECT_DIR%"

if exist "%BUNDLED_PYTHON%" (
  "%BUNDLED_PYTHON%" "%PROJECT_DIR%main.py" --demo --delay 0
  exit /b %ERRORLEVEL%
)

where python >nul 2>nul
if %ERRORLEVEL%==0 (
  python "%PROJECT_DIR%main.py" --demo --delay 0
  exit /b %ERRORLEVEL%
)

where py >nul 2>nul
if %ERRORLEVEL%==0 (
  py "%PROJECT_DIR%main.py" --demo --delay 0
  exit /b %ERRORLEVEL%
)

echo No encontre Python. Instala Python o ejecuta desde Codex con el runtime incluido.
exit /b 1

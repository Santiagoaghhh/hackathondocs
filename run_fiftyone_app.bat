@echo off
setlocal

set "PROJECT_DIR=%~dp0"
set "BUNDLED_PYTHON=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
set "BUNDLED_FIFTYONE=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\Scripts\fiftyone.exe"

set "FIFTYONE_DATABASE_DIR=%PROJECT_DIR%.fiftyone\var\lib\mongo"
set "FIFTYONE_PLUGINS_DIR=%PROJECT_DIR%.fiftyone\plugins"
set "FIFTYONE_DEFAULT_DATASET_DIR=%PROJECT_DIR%.fiftyone\datasets"
set "MPLCONFIGDIR=%PROJECT_DIR%.cache\matplotlib"

cd /d "%PROJECT_DIR%"

if exist "%BUNDLED_FIFTYONE%" (
  "%BUNDLED_FIFTYONE%" app launch metroeye_plugin_demo
  exit /b %ERRORLEVEL%
)

where python >nul 2>nul
if %ERRORLEVEL%==0 (
  python -c "import fiftyone" >nul 2>nul
  if %ERRORLEVEL%==0 (
    fiftyone app launch metroeye_plugin_demo
    exit /b %ERRORLEVEL%
  )
)

where fiftyone >nul 2>nul
if %ERRORLEVEL%==0 (
  fiftyone app launch metroeye_plugin_demo
  exit /b %ERRORLEVEL%
)

echo No encontre Python para abrir FiftyOne.
exit /b 1

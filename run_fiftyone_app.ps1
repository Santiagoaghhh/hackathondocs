$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BundledPython = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
$BundledFiftyOne = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\Scripts\fiftyone.exe"

$env:FIFTYONE_DATABASE_DIR = Join-Path $ProjectDir ".fiftyone\var\lib\mongo"
$env:FIFTYONE_PLUGINS_DIR = Join-Path $ProjectDir ".fiftyone\plugins"
$env:FIFTYONE_DEFAULT_DATASET_DIR = Join-Path $ProjectDir ".fiftyone\datasets"
$env:MPLCONFIGDIR = Join-Path $ProjectDir ".cache\matplotlib"

Set-Location $ProjectDir

if (Test-Path $BundledFiftyOne) {
    & $BundledFiftyOne app launch metroeye_plugin_demo
    exit $LASTEXITCODE
}

if (Get-Command fiftyone -ErrorAction SilentlyContinue) {
    fiftyone app launch metroeye_plugin_demo
    exit $LASTEXITCODE
}

Write-Error "No encontre Python para abrir FiftyOne."

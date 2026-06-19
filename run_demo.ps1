$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BundledPython = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"

Set-Location $ProjectDir

if (Test-Path $BundledPython) {
    & $BundledPython "$ProjectDir\main.py" --demo --delay 0
    exit $LASTEXITCODE
}

if (Get-Command python -ErrorAction SilentlyContinue) {
    python "$ProjectDir\main.py" --demo --delay 0
    exit $LASTEXITCODE
}

if (Get-Command py -ErrorAction SilentlyContinue) {
    py "$ProjectDir\main.py" --demo --delay 0
    exit $LASTEXITCODE
}

Write-Error "No encontre Python. Instala Python o ejecuta desde Codex con el runtime incluido."

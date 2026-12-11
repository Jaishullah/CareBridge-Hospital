param([string[]]$Arguments)
$project = Split-Path -Parent $PSScriptRoot
$python = Join-Path $project '.venv\Scripts\python.exe'
$launcher = Join-Path $project 'start.py'
if (Test-Path -LiteralPath $python) {
    & $python $launcher @Arguments
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 $launcher @Arguments
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    & python $launcher @Arguments
} else {
    throw 'Install Python 3.10 or newer before starting CareBridge.'
}
exit $LASTEXITCODE

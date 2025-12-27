param(
    [switch]$WithKey
)

$venv = ".venv"
$pythonWin = "$venv\Scripts\python.exe"

if (-not (Test-Path $venv)) {
    Write-Host 'Creating virtual environment...'
    python -m venv $venv
    & $pythonWin -m pip install --upgrade pip
    & $pythonWin -m pip install -r requirements.txt
} else {
    if (-not (Test-Path $pythonWin)) {
        Write-Host 'Missing python in venv; recreating venv...'
        python -m venv $venv
        & $pythonWin -m pip install --upgrade pip
        & $pythonWin -m pip install -r requirements.txt
    }
}

Write-Host 'Running tests...'
& $pythonWin -m pytest -q
if ($LASTEXITCODE -ne 0) { Write-Host 'Tests failed. Fix and retry.' -ForegroundColor Red; exit 1 }
Write-Host 'Tests passed.' -ForegroundColor Green

# Optionally request API key for test run
if ($WithKey.IsPresent) {
    $key = Read-Host 'Paste your GOOGLE_AI_API_KEY (not saved)'
    $env:GOOGLE_AI_API_KEY = $key
} else {
    $env:GOOGLE_AI_API_KEY = ''
}

$env:FLASK_APP = 'app.py'
$env:FLASK_ENV = 'development'

Write-Host 'Starting Flask on http://127.0.0.1:5000/ (Ctrl+C to stop)'
& $pythonWin -m flask run --host=127.0.0.1 --port=5000

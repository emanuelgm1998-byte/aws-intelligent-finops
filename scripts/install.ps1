$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location $projectRoot
try {
    if (-not (Test-Path ".venv/Scripts/python.exe")) {
        python -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw "Virtual environment creation failed" }
    }
    & .venv/Scripts/python.exe -m pip install -r requirements.lock
    if ($LASTEXITCODE -ne 0) { throw "Python dependency installation failed" }
    npm ci --ignore-scripts --prefix dashboard/frontend
    if ($LASTEXITCODE -ne 0) { throw "Frontend dependency installation failed" }
    npm run build --prefix dashboard/frontend
    if ($LASTEXITCODE -ne 0) { throw "Frontend build failed" }
    & .venv/Scripts/python.exe -m finops_platform demo
    if ($LASTEXITCODE -ne 0) { throw "Local demonstration failed" }
    Write-Output "Ready: .venv/Scripts/python.exe -m finops_platform dashboard"
} finally {
    Pop-Location
}

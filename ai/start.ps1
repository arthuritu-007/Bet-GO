# PowerShell: arranca el servicio de IA de BetGO en http://127.0.0.1:8001
# Requiere el venv en ai/.venv (ver README.md).

$ErrorActionPreference = "Stop"
$aiDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $aiDir ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    Write-Error "No se encontró $python. Crea el venv primero (ver README.md)."
    exit 1
}

Set-Location $aiDir
Write-Host "Arrancando BetGO AI Service en http://127.0.0.1:8001 ..."
& $python -m uvicorn app:app --host 127.0.0.1 --port 8001

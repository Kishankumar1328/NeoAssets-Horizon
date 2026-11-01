# ====================================================================
# NEOBRAM INDUSTRIAL AI PLATFORM - ONE-CLICK STARTUP SCRIPT (.ps1)
# ====================================================================

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " [>] STARTING NEOBRAM INDUSTRIAL AGENT SYSTEM" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host ""

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $ScriptDir) { $ScriptDir = Get-Location }

$BackendPath = Join-Path $ScriptDir "backend"
$FrontendPath = Join-Path $ScriptDir "frontend"

# 1. Start Backend FastAPI Server
Write-Host " [*] [1/2] Launching Backend Server (FastAPI / Uvicorn)..." -ForegroundColor Yellow
Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", "Set-Location '$BackendPath'; Write-Host 'NEOBRAM Backend starting on http://localhost:8000...' -ForegroundColor Green; python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

Start-Sleep -Seconds 2

# 2. Start Frontend Vite Server
Write-Host " [*] [2/2] Launching Frontend App (Vite Dev Server)..." -ForegroundColor Yellow
Start-Process -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", "Set-Location '$FrontendPath'; Write-Host 'NEOBRAM Frontend starting on http://localhost:3000...' -ForegroundColor Green; npm run dev"

Start-Sleep -Seconds 2

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " [+] NEOBRAM SYSTEM STARTED SUCCESSFULLY!" -ForegroundColor Green
Write-Host "  Frontend UI:      http://localhost:3000" -ForegroundColor Green
Write-Host "  Backend API Docs:  http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "  Multi-Agents:      11 Active Agents" -ForegroundColor DarkGray
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host ""

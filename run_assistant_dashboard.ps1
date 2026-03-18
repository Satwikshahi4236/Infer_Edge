#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Integrated AI Assistant + Dashboard Launcher (PowerShell)
    
.DESCRIPTION
    Launches the Streamlit application with chat interface and benchmark dashboard
    
.EXAMPLE
    .\run_assistant_dashboard.ps1
#>

# Color output
function Write-Success { Write-Host $args -ForegroundColor Green }
function Write-Error-Custom { Write-Host $args -ForegroundColor Red }
function Write-Warning-Custom { Write-Host $args -ForegroundColor Yellow }
function Write-Info { Write-Host $args -ForegroundColor Cyan }

Clear-Host

Write-Host @"
=========================================================================
     🤖 AI Assistant + Dashboard Integration
=========================================================================

"@

# Check if virtual environment exists
$venvPath = ".\.venv\Scripts\Activate.ps1"
if (-not (Test-Path $venvPath)) {
    Write-Error-Custom "❌ Virtual environment not found!"
    Write-Host ""
    Write-Host "Please create a virtual environment first:"
    Write-Host "  python -m venv .venv"
    Write-Host "  .\.venv\Scripts\Activate.ps1"
    Write-Host "  pip install -r ollama_bench/requirements.txt"
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Activate virtual environment
Write-Info "Activating virtual environment..."
& $venvPath

# Check if Ollama is running
Write-Info "Checking Ollama connection..."
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -ErrorAction Stop
    Write-Success "✅ Ollama is running!"
} catch {
    Write-Warning-Custom ""
    Write-Warning-Custom "⚠️  WARNING: Ollama does not appear to be running!"
    Write-Warning-Custom ""
    Write-Host "Please start Ollama in another terminal:"
    Write-Host "  ollama serve"
    Write-Host ""
    Write-Host "After starting Ollama, you can proceed with the setup."
    Write-Host ""
    Read-Host "Press Enter to continue anyway, or Ctrl+C to cancel"
}

Write-Host ""
Write-Success "✅ Starting Integrated AI Assistant + Dashboard..."
Write-Host ""
Write-Info "📱 Open: http://localhost:8501"
Write-Info "📱 Press Ctrl+C in this window to stop"
Write-Host ""

# Run the Streamlit app
streamlit run ollama_bench\scripts\assistant_with_dashboard.py

Write-Host ""
Read-Host "Press Enter to exit"

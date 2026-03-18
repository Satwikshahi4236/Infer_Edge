@echo off
REM Integrated AI Assistant + Dashboard Launcher
REM This script launches the Streamlit app with the interactive assistant and benchmark dashboard

echo =========================================================================
echo     🤖 AI Assistant + Dashboard Integration
echo =========================================================================
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo ❌ Virtual environment not found!
    echo.
    echo Please create a virtual environment first:
    echo   python -m venv .venv
    echo   .\.venv\Scripts\Activate.ps1
    echo   pip install -r ollama_bench/requirements.txt
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Check if Ollama is running
echo Checking Ollama connection...
curl -s http://localhost:11434/api/tags >nul 2>&1

if errorlevel 1 (
    echo.
    echo ⚠️  WARNING: Ollama does not appear to be running!
    echo.
    echo Please start Ollama in another terminal:
    echo   ollama serve
    echo.
    echo After starting Ollama, you can proceed with the setup.
    echo.
    pause
)

echo.
echo ✅ Starting Integrated AI Assistant + Dashboard...
echo.
echo 📱 Open: http://localhost:8501
echo.

REM Run the Streamlit app
streamlit run ollama_bench\scripts\assistant_with_dashboard.py

pause

@echo off
setlocal

cd /d "%~dp0"
set "ROOT=%~dp0"
set "BACKEND=%ROOT%backend"
set "FRONTEND=%ROOT%frontend"
set "PYTHON_CMD=C:\Users\18435\.conda\envs\aoi\python.exe"

if not exist "%PYTHON_CMD%" (
  set "PYTHON_CMD=python"
)

if not exist "%BACKEND%\.env" (
  if exist "%BACKEND%\.env.example" (
    copy "%BACKEND%\.env.example" "%BACKEND%\.env" >nul
    echo Created backend\.env from backend\.env.example. Please check MySQL settings if the backend cannot read data.
  )
)

if not exist "%FRONTEND%\node_modules" (
  echo Installing frontend dependencies...
  pushd "%FRONTEND%"
  call npm install
  if errorlevel 1 (
    echo npm install failed. Please check Node.js/npm.
    pause
    exit /b 1
  )
  popd
)

echo Starting AOI backend on http://127.0.0.1:5000
start "AOI Backend :5000" /D "%BACKEND%" cmd /k "%PYTHON_CMD% run.py"

timeout /t 2 /nobreak >nul

echo Starting AOI frontend on http://localhost:5173
start "AOI Frontend :5173" /D "%FRONTEND%" cmd /k "npm run dev -- --host 0.0.0.0"

timeout /t 2 /nobreak >nul
start "" "http://localhost:5173"

echo Started. Close this window after the browser opens.
pause

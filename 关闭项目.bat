@echo off
setlocal

echo Stopping AOI local demo ports...

for %%P in (5000 5173) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr ":%%P " ^| findstr "LISTENING"') do (
    echo Killing PID %%A on port %%P
    taskkill /PID %%A /F >nul 2>nul
  )
)

echo Done. Backend :5000 and frontend :5173 listeners have been closed if they were running.
pause

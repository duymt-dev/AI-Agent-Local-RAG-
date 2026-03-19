@echo off
setlocal ENABLEDELAYEDEXPANSION

:: URL to wait for
set "URL=http://localhost:5000/"

:: Launch mode: kiosk (default) or fullscreen
set "MODE=kiosk"
if /I "%~1"=="fullscreen" set "MODE=fullscreen"
if /I "%~1"=="kiosk" set "MODE=kiosk"

:: Start Python server in D:/Bamboo
echo Starting Python server in D:/Bamboo...
cd /d D:\Bamboo
if errorlevel 1 (
	echo ERROR: Cannot change to D:\Bamboo directory!
	pause
	exit /b 1
)

:: Launch Python server in a new terminal window
start "Python Server - Co-opBank" cmd /k "python main.py"
if errorlevel 1 (
	echo ERROR: Failed to start Python server!
	pause
	exit /b 1
)

echo Python server started. Waiting for %URL% to be available...

:: Poll until the URL responds (HTTP < 400). Use curl.exe explicitly
:wait
curl.exe -fs --connect-timeout 2 --max-time 2 "%URL%" >NUL 2>&1
if errorlevel 1 (
	rem Not up yet; wait and retry
	timeout /t 2 /nobreak >NUL
	goto wait
)

echo Service is up. Launching Microsoft Edge (%MODE%)...

:launch
rem Try common Edge locations; fall back to PATH 'msedge'
set "EDGE=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" set "EDGE=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" set "EDGE=msedge"

set "COMMON_ARGS=--new-window --no-first-run --disable-first-run-ui"
if /I "%MODE%"=="kiosk" (
	set "LAUNCH_ARGS=--kiosk --edge-kiosk-type=fullscreen %COMMON_ARGS%"
) else (
	set "LAUNCH_ARGS=--start-fullscreen %COMMON_ARGS%"
)

start "" "%EDGE%" %LAUNCH_ARGS% "%URL%"

endlocal
exit /b 0


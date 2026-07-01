@echo off
setlocal

set "PYTHON=C:\Users\Austi\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe"
set "SCRIPT=%~dp0store\server.py"

if "%~1"=="" goto usage
if /I "%~1"=="server" goto server
if /I "%~1"=="seed" goto seed
if /I "%~1"=="reset" goto reset
goto usage

:server
echo Starting store...
"%PYTHON%" "%SCRIPT%"
goto end

:seed
echo Seeding store data...
"%PYTHON%" "%~dp0store\seed-from-arbitrage.py"
goto end

:reset
echo Resetting store database...
if exist "%~dp0store\data\store.sqlite3" del /f "%~dp0store\data\store.sqlite3"
echo Done.
goto end

:usage
echo Usage: store-cli.bat ^<server^|seed^|reset^>

:end
endlocal

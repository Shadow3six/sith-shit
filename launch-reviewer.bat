@echo off
echo Starting Soul Trippy Design Reviewer...
cd /d C:\Users\Austi\set4lyfe-mock\reviewer
start "Review Server" python server.py
timeout /t 2 /nobreak > nul
start http://127.0.0.1:8899/
echo Reviewer open in browser.

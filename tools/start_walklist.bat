@echo off
chcp 65001 >nul
cd /d "%~dp0.."
echo WalkList v3 로컬 서버를 시작합니다 (http://localhost:8090) ...
start "" "http://localhost:8090"
python tools\server.py 8090
pause

@echo off
title Dukandar AI Suite Server
cd /d "%~dp0"
echo Starting Dukandar AI Server on http://127.0.0.1:8000
python -m uvicorn server:app --host 0.0.0.0 --port 8000
pause

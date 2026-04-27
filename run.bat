@echo off
REM Starts the Abona AI Bot on port 8000 (Windows).
REM First run will auto-seed the SQLite test DB with sample products.

cd /d "%~dp0\bot"
uvicorn main:app --reload --port 8000

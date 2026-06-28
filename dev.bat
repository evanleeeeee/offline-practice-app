@echo off
chcp 65001 >nul
cd /d "%~dp0"
call .venv\Scripts\activate.bat 2>nul
if not exist ".venv" (
    python -m venv .venv
    call .venv\Scripts\activate.bat
    pip install -r requirements.txt -q
)
echo 后端: http://127.0.0.1:8765
echo 前端开发: 运行 dev-frontend.bat  (http://127.0.0.1:5173)
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8765

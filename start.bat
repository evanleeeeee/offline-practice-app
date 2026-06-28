@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 本地刷题软件

echo ========================================
echo   本地刷题软件
echo ========================================
echo.

if not exist "backend\static\index.html" (
    echo 提示: 未找到 frontend 页面 backend\static\
    echo.
    echo 开发机请先运行 build.bat
    echo 复制到其他电脑请先运行 pack.bat
    echo.
    pause
    exit /b 1
)

echo 步骤 1/2: 检查 Python 环境...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\ensure-python.ps1"
if errorlevel 1 (
    echo.
    echo 错误: Python 环境配置失败
    pause
    exit /b 1
)

set "PYEXE="
if exist ".venv\Scripts\python.exe" (
    call .venv\Scripts\activate.bat
    set "PYEXE=python"
) else if exist "runtime\python\python.exe" (
    set "PYEXE=runtime\python\python.exe"
) else (
    echo 错误: 未找到 Python 解释器
    pause
    exit /b 1
)

echo 步骤 2/2: 启动服务...
echo 服务地址: http://127.0.0.1:8765
echo 关闭本窗口即可停止服务
echo.

start "quiz-server" /MIN "%PYEXE%" -m uvicorn backend.main:app --host 127.0.0.1 --port 8765

echo 等待服务就绪...
set /a RETRY=0
:wait_loop
timeout /t 1 /nobreak >nul
set /a RETRY+=1
powershell -NoProfile -Command "try { (Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8765/api/health' -TimeoutSec 2).StatusCode -eq 200 | Out-Null; exit 0 } catch { exit 1 }"
if errorlevel 1 (
    if %RETRY% LSS 15 goto wait_loop
    echo 警告: 服务启动较慢，请稍后手动打开浏览器
) else (
    start "" http://127.0.0.1:8765
)

echo.
echo 服务已启动。若浏览器未自动打开，请访问 http://127.0.0.1:8765
pause

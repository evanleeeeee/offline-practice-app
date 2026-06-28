@echo off
chcp 65001 >nul
cd /d "%~dp0frontend"
set "NPM=C:\Program Files\nodejs\npm.cmd"
if not exist "%NPM%" (
    where npm >nul 2>&1
    if errorlevel 1 (
        echo [错误] 未找到 npm。请安装 Node.js 18+ 或确认已安装到 C:\Program Files\nodejs\
        pause
        exit /b 1
    )
    set "NPM=npm"
)
if not exist "node_modules" (
    echo [dev-frontend] 安装依赖…
    call "%NPM%" install
)
echo [dev-frontend] http://127.0.0.1:5173
call "%NPM%" run dev

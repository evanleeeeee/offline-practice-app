@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [build] 构建前端（仅开发者需要，目标电脑无需 Node.js）
set "NPM=C:\Program Files\nodejs\npm.cmd"
if not exist "%NPM%" (
    where npm >nul 2>&1
    if errorlevel 1 (
        echo [错误] 未找到 npm。请先安装 Node.js 18+ 后再运行 build.bat
        echo 下载: https://nodejs.org/
        pause
        exit /b 1
    )
    set "NPM=npm"
)
cd frontend
if not exist "node_modules" call "%NPM%" install
call "%NPM%" run build
cd ..
if exist "backend\static\index.html" (
    echo [build] 完成！frontend 已输出到 backend\static\
    echo 现在可将整个项目文件夹复制到其他电脑，直接运行 start.bat
) else (
    echo [build] 构建失败
    pause
    exit /b 1
)
pause

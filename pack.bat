@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [pack] 准备可分发包...

if not exist "backend\static\index.html" (
    echo 前端未构建，正在运行 build.bat ...
    call build.bat
    if errorlevel 1 exit /b 1
)

set OUT=release\本地刷题软件
if exist "release" rmdir /s /q release
mkdir "%OUT%" 2>nul

echo 复制文件...
xcopy /E /I /Y backend "%OUT%\backend\" >nul
xcopy /E /I /Y docs "%OUT%\docs\" >nul
xcopy /E /I /Y scripts "%OUT%\scripts\" >nul
xcopy /E /I /Y templates "%OUT%\templates\" 2>nul
copy /Y requirements.txt "%OUT%\" >nul
copy /Y start.bat "%OUT%\" >nul
copy /Y README.md "%OUT%\" >nul

echo.
echo [pack] 完成！分发文件夹: %OUT%
echo 将整个 release\本地刷题软件 文件夹复制到 U 盘或其他电脑即可。
echo 目标电脑只需双击 start.bat，无需安装 Node.js。
pause

@echo off
setlocal
cd /d %~dp0

echo ==========================================
echo    麻将馆+副食收银管理系统 启动中...
echo ==========================================

:: 检查虚拟环境
if not exist venv (
    echo [错误] 虚拟环境 venv 不存在，请先初始化环境。
    pause
    exit /b
)

:: 启动后端 (新窗口运行)
echo [1/2] 正在启动后端服务...
set PYTHONPATH=%cd%\backend
start "POS-Backend" .\venv\Scripts\python.exe backend\run.py

:: 等待几秒
timeout /t 5 /nobreak > nul

:: 检查前端工程与构建产物
if not exist frontend\package.json (
    echo [警告] 缺少 frontend\package.json，前端工程不完整。
    echo 请先检查 frontend 目录后再启动。
) else if not exist frontend\dist (
    echo [警告] 前端未构建，将无法通过后台直接访问 UI。
    echo 建议执行: cd frontend ^&^& npm install ^&^& npm run build
)

:: 尝试打开默认浏览器
echo [2/2] 正在启动主界面...
start http://127.0.0.1:8000

echo.
echo 系统已启动！请勿关闭弹出的黑窗口（后端服务）。
echo ==========================================
pause

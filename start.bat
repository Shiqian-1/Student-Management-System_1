@echo off
echo ========================================
echo 学生会人员变动系统 - 快速启动脚本
echo ========================================
echo.

echo [1/3] 检查Python环境...
python --version
if %errorlevel% neq 0 (
    echo 错误: 未找到Python，请先安装Python
    pause
    exit /b 1
)

echo.
echo [2/3] 检查依赖...
pip show Flask >nul 2>&1
if %errorlevel% neq 0 (
    echo 正在安装依赖...
    pip install -r requirements.txt
)

echo.
echo [3/3] 启动Flask应用...
echo.
echo 应用将在 http://127.0.0.1:5000 启动
echo 如果需要让其他人访问，请使用ngrok
echo.
echo 按 Ctrl+C 停止应用
echo.

python app.py

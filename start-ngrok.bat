@echo off
echo ========================================
echo 使用ngrok让其他人访问系统
echo ========================================
echo.

echo 步骤1: 确保Flask应用正在运行...
echo 请先运行 start.bat 启动应用
echo.
pause

echo.
echo 步骤2: 启动ngrok...
echo.
echo ngrok将创建一个公网地址，你可以分享给其他人
echo.
echo 注意: 每次重启ngrok，地址会变化
echo.

ngrok http 5000

pause

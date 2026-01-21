@echo off
chcp 65001 >nul
echo ========================================
echo 将代码推送到GitHub
echo ========================================
echo.

REM 检查Git是否安装
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Git
    echo 请访问 https://git-scm.com/download 下载并安装Git
    pause
    exit /b 1
)

echo [1/6] 检查Git状态...
git status

echo.
echo [2/6] 添加所有文件到暂存区...
git add .

echo.
echo [3/6] 创建提交...
set /p commit_msg="请输入提交信息（默认: Update code）: "
if "%commit_msg%"=="" set commit_msg=Update code
git commit -m "%commit_msg%"

echo.
echo [4/6] 检查远程仓库...
git remote -v | findstr "origin" >nul
if %errorlevel% neq 0 (
    echo 未找到远程仓库，请输入GitHub仓库地址：
    echo.
    echo 示例: https://github.com/你的用户名/仓库名.git
    set /p repo_url="仓库地址: "
    git remote add origin %repo_url%
)

echo.
echo [5/6] 推送代码到GitHub...
git push -u origin main

if %errorlevel% neq 0 (
    echo.
    echo 推送失败！可能的原因：
    echo 1. 需要认证 - 请使用Personal Access Token
    echo 2. 网络问题 - 请检查网络连接
    echo 3. 仓库不存在 - 请确认仓库地址正确
    echo.
    echo 详细指南请查看 GITHUB_GUIDE.md
    pause
    exit /b 1
)

echo.
echo ========================================
echo 推送成功！
echo ========================================
echo.
echo 访问你的GitHub仓库查看代码
echo.
pause

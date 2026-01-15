@echo off
chcp 65001 >nul
echo ========================================
echo 快速部署到Render - 准备脚本
echo ========================================
echo.
echo 此脚本将帮助你准备代码并上传到GitHub
echo 然后你可以在Render上部署
echo.
echo 步骤：
echo 1. 确保已安装Git
echo 2. 确保已有GitHub账号
echo 3. 按任意键继续...
pause

echo.
echo 正在检查Git...
git --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Git，请先安装Git
    echo 下载地址: https://git-scm.com/download/win
    pause
    exit
)

echo [成功] Git已安装
echo.

echo 请输入GitHub仓库地址（例如: https://github.com/你的用户名/stock-limit-up-tool.git）
set /p repo_url="仓库URL: "

echo.
echo 正在初始化Git仓库...
if exist .git (
    echo Git仓库已存在
) else (
    git init
    echo Git仓库初始化完成
)

echo.
echo 正在添加文件...
git add .

echo.
echo 请输入提交信息（直接回车使用默认）:
set /p commit_msg="提交信息: "
if "%commit_msg%"=="" set commit_msg=Initial commit for Render deployment

git commit -m "%commit_msg%"

echo.
echo 正在添加远程仓库...
git remote remove origin 2>nul
git remote add origin %repo_url%

echo.
echo 正在推送到GitHub...
git branch -M main
git push -u origin main

if errorlevel 1 (
    echo.
    echo [错误] 推送失败，可能的原因：
    echo 1. 仓库URL不正确
    echo 2. 未配置GitHub认证
    echo 3. 网络问题
    echo.
    echo 请手动执行以下命令：
    echo   git remote add origin %repo_url%
    echo   git push -u origin main
    pause
    exit
)

echo.
echo ========================================
echo [成功] 代码已推送到GitHub！
echo ========================================
echo.
echo 下一步：
echo 1. 访问 https://render.com
echo 2. 使用GitHub账号登录
echo 3. 点击 "New +" → "Web Service"
echo 4. 选择你的仓库
echo 5. 配置：
echo    - Build Command: pip install -r requirements.txt
echo    - Start Command: python app.py
echo    - Plan: Free
echo 6. 点击 "Create Web Service"
echo 7. 等待部署完成
echo.
echo 详细步骤请查看：部署到Render-详细步骤.md
echo.
pause

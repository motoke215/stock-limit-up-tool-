@echo off
chcp 65001 >nul
echo ========================================
echo GitHub代码上传助手
echo ========================================
echo.
echo 此脚本将帮助你上传代码到GitHub
echo.
echo 前提条件：
echo 1. 已注册GitHub账号
echo 2. 已创建GitHub仓库
echo 3. 已安装Git
echo.
echo ========================================
echo.

:: 检查Git是否安装
git --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Git！
    echo.
    echo 请先安装Git：
    echo 1. 访问 https://git-scm.com/download/win
    echo 2. 下载并安装Git
    echo 3. 重新运行此脚本
    echo.
    pause
    exit /b 1
)

echo [成功] Git已安装
echo.

:: 检查是否在项目目录
if not exist "app.py" (
    echo [错误] 未找到app.py文件
    echo 请确保在项目目录运行此脚本
    echo 当前目录: %CD%
    echo.
    pause
    exit /b 1
)

echo [成功] 项目目录正确
echo.

:: 进入项目目录
cd /d "%~dp0"

echo ========================================
echo 步骤1: 配置Git（如果还没配置）
echo ========================================
echo.

:: 检查Git配置
git config --global user.name >nul 2>&1
if errorlevel 1 (
    echo 检测到Git未配置，需要设置用户名和邮箱
    echo.
    set /p git_username="请输入GitHub用户名: "
    set /p git_email="请输入GitHub邮箱: "
    
    git config --global user.name "%git_username%"
    git config --global user.email "%git_email%"
    
    echo.
    echo [成功] Git配置完成
    echo.
) else (
    echo Git已配置：
    git config --global user.name
    git config --global user.email
    echo.
)

echo ========================================
echo 步骤2: 初始化Git仓库
echo ========================================
echo.

if exist ".git" (
    echo Git仓库已存在，跳过初始化
) else (
    git init
    echo [成功] Git仓库初始化完成
)

echo.

echo ========================================
echo 步骤3: 添加文件
echo ========================================
echo.

git add .
echo [成功] 文件已添加到暂存区
echo.

echo ========================================
echo 步骤4: 提交文件
echo ========================================
echo.

set /p commit_msg="请输入提交信息（直接回车使用默认）: "
if "%commit_msg%"=="" set commit_msg=Initial commit: 早盘竞价打板工具

git commit -m "%commit_msg%"
if errorlevel 1 (
    echo.
    echo [警告] 提交失败，可能是没有更改的文件
    echo 继续执行...
) else (
    echo [成功] 文件已提交
)
echo.

echo ========================================
echo 步骤5: 添加远程仓库
echo ========================================
echo.

echo 请输入你的GitHub仓库地址
echo 格式: https://github.com/用户名/仓库名.git
echo 示例: https://github.com/zhangsan/stock-limit-up-tool.git
echo.
set /p repo_url="仓库URL: "

if "%repo_url%"=="" (
    echo [错误] 仓库URL不能为空
    pause
    exit /b 1
)

:: 删除已存在的远程仓库（如果有）
git remote remove origin 2>nul

:: 添加远程仓库
git remote add origin "%repo_url%"
if errorlevel 1 (
    echo [错误] 添加远程仓库失败
    echo 请检查URL是否正确
    pause
    exit /b 1
)

echo [成功] 远程仓库已添加
echo.

echo ========================================
echo 步骤6: 推送到GitHub
echo ========================================
echo.

git branch -M main 2>nul

echo 正在推送到GitHub...
echo.
echo 注意：如果提示输入用户名和密码
echo - 用户名：输入你的GitHub用户名
echo - 密码：输入Personal Access Token（不是GitHub密码）
echo.
echo 如果还没有Token，请访问：
echo https://github.com/settings/tokens
echo 生成新的token（选择repo权限）
echo.

git push -u origin main

if errorlevel 1 (
    echo.
    echo ========================================
    echo [错误] 推送失败
    echo ========================================
    echo.
    echo 可能的原因：
    echo 1. 用户名或密码（Token）错误
    echo 2. 网络连接问题
    echo 3. 仓库URL不正确
    echo.
    echo 解决方案：
    echo 1. 检查仓库URL是否正确
    echo 2. 确认已创建Personal Access Token
    echo 3. 检查网络连接
    echo.
    echo 手动操作命令：
    echo   git push -u origin main
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo [成功] 代码已成功上传到GitHub！
echo ========================================
echo.
echo 你的仓库地址：
echo %repo_url%
echo.
echo 下一步：
echo 1. 访问上面的地址查看你的代码
echo 2. 查看"部署到Render-详细步骤.md"部署应用
echo.
pause

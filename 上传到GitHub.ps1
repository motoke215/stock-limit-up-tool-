# GitHub上传脚本 - PowerShell版本
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "GitHub代码上传助手" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查Git是否可用
$gitPath = Get-Command git -ErrorAction SilentlyContinue
if (-not $gitPath) {
    Write-Host "[错误] 未检测到Git！" -ForegroundColor Red
    Write-Host ""
    Write-Host "请确保：" -ForegroundColor Yellow
    Write-Host "1. Git已正确安装" -ForegroundColor Yellow
    Write-Host "2. 已重新打开PowerShell窗口（让环境变量生效）" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "如果已安装Git，请关闭此窗口，重新打开PowerShell再运行" -ForegroundColor Yellow
    Read-Host "按回车键退出"
    exit
}

Write-Host "[成功] Git已安装: $($gitPath.Source)" -ForegroundColor Green
Write-Host ""

# 检查是否在项目目录
if (-not (Test-Path "app.py")) {
    Write-Host "[错误] 未找到app.py文件" -ForegroundColor Red
    Write-Host "请确保在项目目录运行此脚本" -ForegroundColor Yellow
    Read-Host "按回车键退出"
    exit
}

Write-Host "[成功] 项目目录正确" -ForegroundColor Green
Write-Host ""

# 检查Git配置
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "步骤1: 检查Git配置" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$gitName = git config --global user.name 2>$null
$gitEmail = git config --global user.email 2>$null

if ($gitName -and $gitEmail) {
    Write-Host "Git已配置：" -ForegroundColor Green
    Write-Host "  用户名: $gitName" -ForegroundColor White
    Write-Host "  邮箱: $gitEmail" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host "Git未配置，需要设置用户名和邮箱" -ForegroundColor Yellow
    Write-Host ""
    $gitName = Read-Host "请输入GitHub用户名"
    $gitEmail = Read-Host "请输入GitHub邮箱"
    
    git config --global user.name $gitName
    git config --global user.email $gitEmail
    
    Write-Host "[成功] Git配置完成" -ForegroundColor Green
    Write-Host ""
}

# 初始化Git仓库
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "步骤2: 初始化Git仓库" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

if (Test-Path ".git") {
    Write-Host "Git仓库已存在，跳过初始化" -ForegroundColor Yellow
} else {
    git init
    Write-Host "[成功] Git仓库初始化完成" -ForegroundColor Green
}
Write-Host ""

# 添加文件
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "步骤3: 添加文件" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

git add .
Write-Host "[成功] 文件已添加到暂存区" -ForegroundColor Green
Write-Host ""

# 提交文件
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "步骤4: 提交文件" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$commitMsg = Read-Host "请输入提交信息（直接回车使用默认）"
if ([string]::IsNullOrWhiteSpace($commitMsg)) {
    $commitMsg = "Initial commit: 早盘竞价打板工具"
}

git commit -m $commitMsg
if ($LASTEXITCODE -eq 0) {
    Write-Host "[成功] 文件已提交" -ForegroundColor Green
} else {
    Write-Host "[警告] 提交失败，可能是没有更改的文件，继续执行..." -ForegroundColor Yellow
}
Write-Host ""

# 添加远程仓库
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "步骤5: 添加远程仓库" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "请输入你的GitHub仓库地址" -ForegroundColor Yellow
Write-Host "格式: https://github.com/用户名/仓库名.git" -ForegroundColor White
Write-Host "示例: https://github.com/zhangsan/stock-limit-up-tool.git" -ForegroundColor White
Write-Host ""
$repoUrl = Read-Host "仓库URL"

if ([string]::IsNullOrWhiteSpace($repoUrl)) {
    Write-Host "[错误] 仓库URL不能为空" -ForegroundColor Red
    Read-Host "按回车键退出"
    exit
}

# 删除已存在的远程仓库（如果有）
git remote remove origin 2>$null

# 添加远程仓库
git remote add origin $repoUrl
if ($LASTEXITCODE -ne 0) {
    Write-Host "[错误] 添加远程仓库失败" -ForegroundColor Red
    Write-Host "请检查URL是否正确" -ForegroundColor Yellow
    Read-Host "按回车键退出"
    exit
}

Write-Host "[成功] 远程仓库已添加" -ForegroundColor Green
Write-Host ""

# 推送到GitHub
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "步骤6: 推送到GitHub" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

git branch -M main 2>$null

Write-Host "正在推送到GitHub..." -ForegroundColor Yellow
Write-Host ""
Write-Host "注意：如果提示输入用户名和密码" -ForegroundColor Yellow
Write-Host "- 用户名：输入你的GitHub用户名" -ForegroundColor White
Write-Host "- 密码：输入Personal Access Token（不是GitHub密码）" -ForegroundColor White
Write-Host ""
Write-Host "如果还没有Token，请访问：" -ForegroundColor Yellow
Write-Host "https://github.com/settings/tokens" -ForegroundColor Cyan
Write-Host "生成新的token（选择repo权限）" -ForegroundColor Yellow
Write-Host ""

git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "[成功] 代码已成功上传到GitHub！" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "你的仓库地址：" -ForegroundColor Cyan
    Write-Host $repoUrl -ForegroundColor White
    Write-Host ""
    Write-Host "下一步：" -ForegroundColor Yellow
    Write-Host "1. 访问上面的地址查看你的代码" -ForegroundColor White
    Write-Host "2. 查看'部署到Render-详细步骤.md'部署应用" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "[错误] 推送失败" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "可能的原因：" -ForegroundColor Yellow
    Write-Host "1. 用户名或密码（Token）错误" -ForegroundColor White
    Write-Host "2. 网络连接问题" -ForegroundColor White
    Write-Host "3. 仓库URL不正确" -ForegroundColor White
    Write-Host ""
    Write-Host "解决方案：" -ForegroundColor Yellow
    Write-Host "1. 检查仓库URL是否正确" -ForegroundColor White
    Write-Host "2. 确认已创建Personal Access Token" -ForegroundColor White
    Write-Host "3. 检查网络连接" -ForegroundColor White
    Write-Host ""
    Write-Host "手动操作命令：" -ForegroundColor Yellow
    Write-Host "  git push -u origin main" -ForegroundColor White
    Write-Host ""
}

Read-Host "按回车键退出"

@echo off
chcp 65001 >nul
echo ========================================
echo 早盘竞价打板工具 - 手机版
echo ========================================
echo.
echo 正在启动Web服务...
echo.
echo 启动后：
echo 1. 在手机浏览器访问显示的IP地址
echo 2. 确保手机和电脑在同一WiFi网络
echo 3. 按 Ctrl+C 停止服务
echo.
echo ========================================
echo.

python app.py

pause

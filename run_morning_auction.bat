@echo off
chcp 65001 >nul
echo ========================================
echo 早盘竞价打板工具
echo ========================================
echo.
echo 请选择运行模式:
echo 1. 单次运行（仅在9:20-9:24:50有效）
echo 2. 定时任务模式（自动在竞价时间段运行）
echo 3. 测试模式（忽略时间限制）
echo.
set /p choice=请输入选项 (1/2/3): 

if "%choice%"=="1" (
    echo.
    echo 开始执行单次分析...
    python 竞价板板工具.py --mode once
) else if "%choice%"=="2" (
    echo.
    echo 启动定时任务模式（按Ctrl+C停止）...
    python 竞价板板工具.py --mode schedule
) else if "%choice%"=="3" (
    echo.
    echo 运行测试模式...
    python 竞价板板工具.py --mode test
) else (
    echo 无效选项，默认执行测试模式...
    python 竞价板板工具.py --mode test
)

pause
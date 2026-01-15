@echo off
chcp 65001 >nul
echo ========================================
echo A股涨停板打板工具
echo ========================================
echo.
echo 请选择运行模式:
echo 1. 单次分析
echo 2. 持续监控
echo 3. 查看示例
echo.
set /p choice=请输入选项 (1/2/3): 

if "%choice%"=="1" (
    echo.
    echo 开始执行单次分析...
    python main.py --mode analyze
) else if "%choice%"=="2" (
    echo.
    echo 启动持续监控模式（按Ctrl+C停止）...
    python main.py --mode monitor
) else if "%choice%"=="3" (
    echo.
    echo 运行使用示例...
    python example_usage.py
) else (
    echo 无效选项，默认执行单次分析...
    python main.py --mode analyze
)

pause
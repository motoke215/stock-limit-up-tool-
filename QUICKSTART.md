# 快速开始指南

## 5分钟快速上手

### 第一步：安装依赖

```bash
cd C:\Users\motok\stock_limit_up_tool
pip install -r requirements.txt
```

**如果安装akshare遇到问题**:
```bash
pip install akshare --upgrade -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 第二步：运行程序

**方式1: 使用批处理文件（推荐）**
```bash
run.bat
```

**方式2: 命令行运行**
```bash
# 单次分析
python main.py --mode analyze

# 持续监控
python main.py --mode monitor
```

### 第三步：查看结果

分析完成后，结果会保存在 `exports/` 目录：
- `limit_up_analysis_YYYYMMDD_HHMMSS.xlsx` - Excel分析报告
- `limit_up_charts_YYYYMMDD_HHMMSS.html` - 可视化图表（用浏览器打开）

## 常见问题快速解决

### Q1: 提示"ModuleNotFoundError: No module named 'akshare'"
**解决**: 
```bash
pip install akshare --upgrade
```

### Q2: 获取数据失败或超时
**解决**: 
- 检查网络连接
- 等待几分钟后重试（可能是数据源限制）
- 尝试在交易时间（9:30-15:00）运行

### Q3: 数据为空或股票数量为0
**解决**: 
- 确认当前是交易时间
- 确认市场有涨停股票
- 检查config.py中的筛选条件是否过于严格

### Q4: 程序运行很慢
**解决**: 
- 这是正常的，需要获取大量股票数据
- 首次运行会较慢，后续会快一些
- 可以调整config.py减少分析天数

## 自定义配置

编辑 `config.py` 文件：

```python
# 调整连板天数要求
MIN_CONSECUTIVE_DAYS = 3  # 改为3连板以上

# 调整封板强度
STRATEGY_CONFIG = {
    "seal_strength_min": 0.02,  # 提高要求
    # ...
}
```

## 下一步

1. 查看 `README.md` 了解详细功能
2. 查看 `ARCHITECTURE.md` 了解架构设计
3. 查看 `example_usage.py` 学习高级用法
4. 根据实际效果调整策略参数

## 获取帮助

- 查看日志文件: `logs/limit_up_YYYYMMDD.log`
- 检查配置文件: `config.py`
- 查看示例代码: `example_usage.py`
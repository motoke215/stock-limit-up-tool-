"""
配置文件
"""
import os
from datetime import datetime

# 数据源配置
DATA_SOURCE = "akshare"  # 可选: akshare, tushare

# 涨停板判断阈值
LIMIT_UP_THRESHOLD = 0.998  # 涨幅达到99.8%即视为涨停（考虑精度问题）

# 连板天数配置
MIN_CONSECUTIVE_DAYS = 2  # 最少连板天数
MAX_CONSECUTIVE_DAYS = 10  # 最多连板天数（用于筛选）

# 策略筛选参数
STRATEGY_CONFIG = {
    # 封板强度（封单金额/流通市值）
    "seal_strength_min": 0.0,  # 最小封单强度0%（放宽条件）
    "seal_strength_max": 1.0,  # 最大封单强度100%
    
    # 换手率
    "turnover_rate_min": 0.0,  # 最小换手率0%（放宽条件）
    "turnover_rate_max": 1.0,  # 最大换手率100%
    
    # 成交量
    "volume_ratio_min": 0.0,  # 量比最小0倍（放宽条件）
    "volume_ratio_max": 100.0,  # 量比最大100倍
    
    # 市值范围（单位：亿元）
    "market_cap_min": 0,  # 最小市值0亿（放宽条件）
    "market_cap_max": 10000,  # 最大市值10000亿
    
    # 排除ST股票
    "exclude_st": False,  # 暂时不排除，看所有股票
    
    # 排除停牌股票
    "exclude_suspended": True,
}

# 监控配置
MONITOR_CONFIG = {
    "update_interval": 60,  # 更新间隔（秒）
    "alert_on_new_limit_up": True,  # 新涨停提醒
    "alert_on_consecutive": True,  # 连板提醒
    "alert_on_break_seal": True,  # 开板提醒
}

# 数据库配置
DB_PATH = os.path.join(os.path.dirname(__file__), "data", "stock_data.db")

# 日志配置
LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
LOG_FILE = os.path.join(LOG_DIR, f"limit_up_{datetime.now().strftime('%Y%m%d')}.log")

# 数据存储目录
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
EXPORT_DIR = os.path.join(os.path.dirname(__file__), "exports")

# 创建必要的目录
for dir_path in [LOG_DIR, DATA_DIR, EXPORT_DIR]:
    os.makedirs(dir_path, exist_ok=True)
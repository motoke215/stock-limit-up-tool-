"""
早盘竞价打板工具 - 定时任务版本
自动在9:20-9:24:50之间运行分析
"""
import schedule
import time
from datetime import datetime, time as dt_time
import logging
import sys

# 设置控制台编码
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

from morning_auction_tool import run_auction_analysis

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)

logger = logging.getLogger(__name__)


def is_trading_day():
    """判断是否为交易日"""
    today = datetime.now()
    # 简单判断：周一到周五
    return today.weekday() < 5


def is_auction_time():
    """判断是否在竞价时间段"""
    current_time = datetime.now().time()
    auction_start = dt_time(9, 20)
    auction_end = dt_time(9, 24, 50)
    return auction_start <= current_time <= auction_end


def run_analysis_job():
    """定时任务：运行分析"""
    if not is_trading_day():
        logger.info("今天不是交易日，跳过分析")
        return
    
    if not is_auction_time():
        logger.info("不在竞价时间段，跳过分析")
        return
    
    logger.info("=" * 80)
    logger.info("开始执行早盘竞价分析任务")
    logger.info("=" * 80)
    
    try:
        run_auction_analysis()
    except Exception as e:
        logger.error(f"分析任务执行失败: {e}", exc_info=True)


def start_scheduler():
    """启动定时任务"""
    logger.info("启动早盘竞价分析定时任务...")
    logger.info("将在每个交易日的9:20-9:24:50之间自动运行分析")
    
    # 在竞价时间段内，每10秒运行一次
    schedule.every(10).seconds.do(run_analysis_job)
    
    # 也可以设置具体时间点运行
    schedule.every().day.at("09:20").do(run_analysis_job)
    schedule.every().day.at("09:22").do(run_analysis_job)
    schedule.every().day.at("09:24").do(run_analysis_job)
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("定时任务已停止")


if __name__ == "__main__":
    # 如果当前在竞价时间段，立即运行一次
    if is_trading_day() and is_auction_time():
        logger.info("当前在竞价时间段，立即运行分析...")
        run_analysis_job()
    
    # 启动定时任务
    start_scheduler()

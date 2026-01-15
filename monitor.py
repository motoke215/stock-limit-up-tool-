"""
实时监控模块
"""
import schedule
import time
import logging
from datetime import datetime
from typing import List, Dict, Callable
from data_fetcher import DataFetcher
from limit_up_analyzer import LimitUpAnalyzer
from strategy import StrategyScorer, RiskAnalyzer
from config import MONITOR_CONFIG, STRATEGY_CONFIG

logger = logging.getLogger(__name__)


class LimitUpMonitor:
    """涨停板监控器"""
    
    def __init__(self):
        self.data_fetcher = DataFetcher()
        self.analyzer = LimitUpAnalyzer(self.data_fetcher)
        self.scorer = StrategyScorer()
        self.risk_analyzer = RiskAnalyzer()
        
        self.last_limit_up_stocks = set()  # 上次涨停股票集合
        self.alert_callbacks: List[Callable] = []  # 告警回调函数列表
        
    def register_alert_callback(self, callback: Callable):
        """
        注册告警回调函数
        
        Args:
            callback: 回调函数，接收(alert_type, data)参数
        """
        self.alert_callbacks.append(callback)
    
    def trigger_alert(self, alert_type: str, data: Dict):
        """
        触发告警
        
        Args:
            alert_type: 告警类型
            data: 告警数据
        """
        for callback in self.alert_callbacks:
            try:
                callback(alert_type, data)
            except Exception as e:
                logger.error(f"告警回调执行失败: {e}")
    
    def check_new_limit_up(self, current_limit_up_stocks: set):
        """
        检查新涨停股票
        
        Args:
            current_limit_up_stocks: 当前涨停股票集合
        """
        new_stocks = current_limit_up_stocks - self.last_limit_up_stocks
        
        if new_stocks and MONITOR_CONFIG.get('alert_on_new_limit_up', False):
            for stock_code in new_stocks:
                alert_data = {
                    'type': 'new_limit_up',
                    'code': stock_code,
                    'time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                self.trigger_alert('new_limit_up', alert_data)
                logger.info(f"新涨停股票: {stock_code}")
    
    def check_consecutive_limit_up(self, analyzed_df):
        """
        检查连板股票
        
        Args:
            analyzed_df: 分析后的股票DataFrame
        """
        if MONITOR_CONFIG.get('alert_on_consecutive', False):
            consecutive_stocks = analyzed_df[
                analyzed_df['consecutive_days'] >= 2
            ]
            
            for idx, row in consecutive_stocks.iterrows():
                alert_data = {
                    'type': 'consecutive_limit_up',
                    'code': row['code'],
                    'name': row['name'],
                    'consecutive_days': row['consecutive_days'],
                    'time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                self.trigger_alert('consecutive_limit_up', alert_data)
    
    def update(self):
        """
        执行一次更新检查
        """
        try:
            logger.info("开始监控更新...")
            
            # 获取涨停板股票
            limit_up_df = self.data_fetcher.get_limit_up_stocks()
            
            if limit_up_df.empty:
                logger.warning("未获取到涨停板数据")
                return
            
            # 分析涨停板
            analyzed_df = self.analyzer.analyze_limit_up_pool(limit_up_df)
            
            # 策略筛选
            filtered_df = self.analyzer.filter_by_strategy(analyzed_df, STRATEGY_CONFIG)
            
            # 添加评分
            scored_df = self.scorer.add_scores(filtered_df)
            
            # 添加风险分析
            final_df = self.risk_analyzer.add_risk_analysis(scored_df)
            
            # 检查新涨停
            current_stocks = set(final_df['code'].tolist())
            self.check_new_limit_up(current_stocks)
            self.last_limit_up_stocks = current_stocks
            
            # 检查连板
            self.check_consecutive_limit_up(final_df)
            
            logger.info(f"监控更新完成，共{len(final_df)}只符合条件的股票")
            
            return final_df
            
        except Exception as e:
            logger.error(f"监控更新失败: {e}")
            return None
    
    def start(self, interval: int = None):
        """
        启动监控
        
        Args:
            interval: 更新间隔（秒），None使用配置中的值
        """
        interval = interval or MONITOR_CONFIG.get('update_interval', 60)
        
        logger.info(f"启动监控，更新间隔: {interval}秒")
        
        # 立即执行一次
        self.update()
        
        # 定时执行
        schedule.every(interval).seconds.do(self.update)
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("监控已停止")
    
    def run_once(self):
        """
        执行一次监控（不启动定时任务）
        """
        return self.update()
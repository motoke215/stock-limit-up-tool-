"""
数据获取模块
支持从akshare获取A股实时行情和涨停板数据
"""
import akshare as ak
import pandas as pd
import time
from datetime import datetime
import logging
from typing import Optional, Dict, List

logger = logging.getLogger(__name__)


class DataFetcher:
    """数据获取器"""
    
    def __init__(self):
        self.last_update_time = None
        
    def get_all_stocks_list(self) -> pd.DataFrame:
        """
        获取所有A股股票列表
        """
        try:
            # 获取沪深A股股票列表
            stock_list = ak.stock_info_a_code_name()
            logger.info(f"成功获取股票列表，共{len(stock_list)}只股票")
            return stock_list
        except Exception as e:
            logger.error(f"获取股票列表失败: {e}")
            raise
    
    def get_realtime_quotes(self, symbol: Optional[str] = None) -> pd.DataFrame:
        """
        获取实时行情数据
        
        Args:
            symbol: 股票代码，None表示获取所有股票
            
        Returns:
            包含实时行情数据的DataFrame
        """
        try:
            if symbol:
                # 获取单只股票实时行情
                df = ak.stock_zh_a_spot_em()
                df = df[df['代码'] == symbol]
            else:
                # 获取所有A股实时行情
                df = ak.stock_zh_a_spot_em()
            
            # 标准化列名
            df.columns = ['code', 'name', 'latest_price', 'change_pct', 'change_amount', 
                         'volume', 'turnover', 'high', 'low', 'open', 'pre_close',
                         'amplitude', 'turnover_rate', 'pe_ratio', 'pb_ratio',
                         'total_market_cap', 'circulating_market_cap', 'market_value']
            
            self.last_update_time = datetime.now()
            logger.info(f"成功获取实时行情，共{len(df)}只股票")
            return df
        except Exception as e:
            logger.error(f"获取实时行情失败: {e}")
            raise
    
    def get_limit_up_stocks(self) -> pd.DataFrame:
        """
        获取涨停板股票列表
        """
        try:
            # 方法1: 从涨停板数据接口获取
            try:
                limit_up_df = ak.stock_zt_pool_em(date=datetime.now().strftime("%Y%m%d"))
                logger.info(f"从涨停板接口获取到{len(limit_up_df)}只涨停股票")
                
                # 标准化列名（akshare可能返回中文列名）
                column_mapping = {
                    '代码': 'code',
                    '名称': 'name',
                    '最新价': 'latest_price',
                    '涨跌幅': 'change_pct',
                    '成交量': 'volume',
                    '成交额': 'turnover',
                    '换手率': 'turnover_rate',
                    '流通市值': 'circulating_market_cap',
                    '总市值': 'total_market_cap',
                    '昨收': 'pre_close',
                    '连板数': 'consecutive_days',  # 连板数
                }
                
                for old_name, new_name in column_mapping.items():
                    if old_name in limit_up_df.columns:
                        limit_up_df = limit_up_df.rename(columns={old_name: new_name})
                
                return limit_up_df
            except:
                # 方法2: 从实时行情中筛选涨停股票
                logger.info("涨停板接口不可用，从实时行情中筛选")
                df = self.get_realtime_quotes()
                
                # 计算涨停价（不同板块涨跌幅限制不同）
                # 主板/中小板: 10%, 创业板/科创板: 20%, 北交所: 30%
                def calculate_limit_up_price(row):
                    pre_close = row['pre_close']
                    code = str(row['code'])
                    
                    # 判断板块
                    if code.startswith('688') or code.startswith('689'):  # 科创板
                        return pre_close * 1.20
                    elif code.startswith('300') or code.startswith('301'):  # 创业板
                        return pre_close * 1.20
                    elif code.startswith('8') or code.startswith('4'):  # 北交所
                        return pre_close * 1.30
                    else:  # 主板/中小板
                        return pre_close * 1.10
                
                df['limit_up_price'] = df.apply(calculate_limit_up_price, axis=1)
                
                # 筛选涨停股票（价格接近涨停价）
                limit_up_df = df[
                    (df['latest_price'] >= df['limit_up_price'] * 0.998) &
                    (df['latest_price'] <= df['limit_up_price'] * 1.002)
                ].copy()
                
                logger.info(f"筛选出{len(limit_up_df)}只涨停股票")
                return limit_up_df
                
        except Exception as e:
            logger.error(f"获取涨停板数据失败: {e}")
            raise
    
    def get_stock_history(self, symbol: str, period: str = "daily", 
                         start_date: Optional[str] = None, 
                         end_date: Optional[str] = None) -> pd.DataFrame:
        """
        获取股票历史数据
        
        Args:
            symbol: 股票代码
            period: 周期，可选: daily, weekly, monthly
            start_date: 开始日期，格式: YYYYMMDD
            end_date: 结束日期，格式: YYYYMMDD
        """
        try:
            # akshare的stock_zh_a_hist函数参数
            df = ak.stock_zh_a_hist(
                symbol=symbol, 
                period="daily",  # 日k线
                start_date=start_date or "20200101",
                end_date=end_date or datetime.now().strftime("%Y%m%d"),
                adjust="qfq"  # 前复权
            )
            return df
        except Exception as e:
            logger.error(f"获取股票{symbol}历史数据失败: {e}")
            return pd.DataFrame()
    
    def get_stock_detail(self, symbol: str) -> Dict:
        """
        获取股票详细信息
        """
        try:
            # 获取实时行情
            df = self.get_realtime_quotes(symbol)
            if df.empty:
                return {}
            
            row = df.iloc[0]
            
            # 获取历史数据计算连板天数
            history = self.get_stock_history(symbol)
            
            detail = {
                'code': row['code'],
                'name': row['name'],
                'latest_price': row['latest_price'],
                'change_pct': row['change_pct'],
                'volume': row['volume'],
                'turnover': row['turnover'],
                'turnover_rate': row['turnover_rate'],
                'market_cap': row['circulating_market_cap'],
                'pe_ratio': row['pe_ratio'],
                'pb_ratio': row['pb_ratio'],
            }
            
            return detail
        except Exception as e:
            logger.error(f"获取股票{symbol}详情失败: {e}")
            return {}
"""
涨停板和连板分析模块
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import List, Dict, Optional
from data_fetcher import DataFetcher
from config import LIMIT_UP_THRESHOLD, MIN_CONSECUTIVE_DAYS

logger = logging.getLogger(__name__)


class LimitUpAnalyzer:
    """涨停板和连板分析器"""
    
    def __init__(self, data_fetcher: DataFetcher):
        self.data_fetcher = data_fetcher
        self.consecutive_records = {}  # 记录每只股票的连板情况
        
    def is_limit_up(self, row: pd.Series) -> bool:
        """
        判断股票是否涨停
        
        Args:
            row: 股票数据行
            
        Returns:
            是否涨停
        """
        try:
            code = str(row.get('code', ''))
            latest_price = float(row.get('latest_price', row.get('最新价', 0)))
            pre_close = float(row.get('pre_close', row.get('昨收', latest_price / 1.1)))
            
            # 计算涨停价
            if code.startswith('688') or code.startswith('689'):  # 科创板
                limit_up_price = pre_close * 1.20
            elif code.startswith('300') or code.startswith('301'):  # 创业板
                limit_up_price = pre_close * 1.20
            elif code.startswith('8') or code.startswith('4'):  # 北交所
                limit_up_price = pre_close * 1.30
            else:  # 主板/中小板
                limit_up_price = pre_close * 1.10
            
            # 判断是否涨停（考虑精度问题）
            return abs(latest_price - limit_up_price) / limit_up_price < 0.01
            
        except Exception as e:
            logger.error(f"判断涨停失败: {e}")
            return False
    
    def calculate_seal_strength(self, row: pd.Series) -> float:
        """
        计算封板强度
        
        Args:
            row: 股票数据行
            
        Returns:
            封板强度（封单金额/流通市值）
        """
        try:
            # 估算封单金额（买一量 * 买一价）
            # 注意：akshare可能没有直接提供封单数据，这里用成交量估算
            volume = float(row.get('volume', row.get('成交量', 0)))
            latest_price = float(row.get('latest_price', row.get('最新价', 0)))
            market_cap = float(row.get('circulating_market_cap', row.get('流通市值', row.get('总市值', 0))))
            
            if market_cap > 0:
                # 用成交量估算封单（简化处理）
                seal_amount = volume * latest_price * 0.1  # 假设封单为成交量的10%
                seal_strength = seal_amount / market_cap
                return seal_strength
            return 0.0
        except Exception as e:
            logger.error(f"计算封板强度失败: {e}")
            return 0.0
    
    def analyze_consecutive_limit_up(self, symbol: str, days: int = 10) -> Dict:
        """
        分析连续涨停情况
        
        Args:
            symbol: 股票代码
            days: 分析天数
            
        Returns:
            连板分析结果
        """
        try:
            # 获取历史数据
            end_date = datetime.now().strftime("%Y%m%d")
            start_date = (datetime.now() - timedelta(days=days+5)).strftime("%Y%m%d")
            
            history = self.data_fetcher.get_stock_history(symbol, start_date=start_date, end_date=end_date)
            
            if history.empty:
                return {
                    'consecutive_days': 0,
                    'is_limit_up_today': False,
                    'limit_up_dates': []
                }
            
            # 标准化列名
            if '日期' in history.columns:
                history = history.rename(columns={'日期': 'date', '收盘': 'close', '开盘': 'open'})
            
            # 计算每日是否涨停
            limit_up_dates = []
            consecutive_days = 0
            is_limit_up_today = False
            
            # 从最新日期往前遍历
            history = history.sort_values('date', ascending=False).reset_index(drop=True)
            
            for idx, row in history.iterrows():
                date = row['date']
                close = float(row['close'])
                open_price = float(row['open'])
                
                # 计算前一日收盘价（作为参考）
                if idx < len(history) - 1:
                    prev_close = float(history.iloc[idx + 1]['close'])
                else:
                    prev_close = close / 1.10  # 假设前一日收盘价
                
                # 判断是否涨停
                if symbol.startswith('688') or symbol.startswith('689'):
                    limit_up_price = prev_close * 1.20
                elif symbol.startswith('300') or symbol.startswith('301'):
                    limit_up_price = prev_close * 1.20
                elif symbol.startswith('8') or symbol.startswith('4'):
                    limit_up_price = prev_close * 1.30
                else:
                    limit_up_price = prev_close * 1.10
                
                is_limit_up = abs(close - limit_up_price) / limit_up_price < 0.01
                
                if is_limit_up:
                    limit_up_dates.append(date)
                    if idx == 0:  # 今天
                        is_limit_up_today = True
                        consecutive_days += 1
                    elif consecutive_days == 0 or limit_up_dates[-2] == history.iloc[idx-1]['date']:
                        consecutive_days += 1
                    else:
                        break
                else:
                    if idx == 0:
                        break
                    else:
                        consecutive_days = 0
                        break
            
            return {
                'consecutive_days': consecutive_days,
                'is_limit_up_today': is_limit_up_today,
                'limit_up_dates': limit_up_dates[:consecutive_days],
                'total_limit_up_days': len(limit_up_dates)
            }
            
        except Exception as e:
            logger.error(f"分析股票{symbol}连板情况失败: {e}")
            return {
                'consecutive_days': 0,
                'is_limit_up_today': False,
                'limit_up_dates': [],
                'total_limit_up_days': 0
            }
    
    def analyze_limit_up_pool(self, limit_up_df: pd.DataFrame) -> pd.DataFrame:
        """
        分析涨停板股票池
        
        Args:
            limit_up_df: 涨停股票DataFrame
            
        Returns:
            增强后的分析结果DataFrame
        """
        try:
            # 标准化列名（处理akshare可能返回的中文列名）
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
            }
            
            # 重命名列
            for old_name, new_name in column_mapping.items():
                if old_name in limit_up_df.columns:
                    limit_up_df = limit_up_df.rename(columns={old_name: new_name})
            
            # 确保code列存在
            if 'code' not in limit_up_df.columns:
                # 尝试其他可能的列名
                for col in limit_up_df.columns:
                    if '代码' in str(col) or 'code' in str(col).lower():
                        limit_up_df = limit_up_df.rename(columns={col: 'code'})
                        break
            
            result_list = []
            
            for idx, row in limit_up_df.iterrows():
                # 获取股票代码
                if 'code' in limit_up_df.columns:
                    symbol = str(row['code'])
                else:
                    # 如果还是没有code列，尝试第一列
                    symbol = str(row.iloc[0])
                
                # 基础信息（使用get方法安全获取，如果不存在则尝试其他列名或使用默认值）
                analysis = {
                    'code': symbol,
                    'name': row.get('name', row.get('名称', '')),
                    'latest_price': float(row.get('latest_price', row.get('最新价', 0))),
                    'change_pct': float(row.get('change_pct', row.get('涨跌幅', 0))),
                    'volume': float(row.get('volume', row.get('成交量', 0))),
                    'turnover': float(row.get('turnover', row.get('成交额', 0))),
                    'turnover_rate': float(row.get('turnover_rate', row.get('换手率', 0))),
                    'market_cap': float(row.get('circulating_market_cap', row.get('流通市值', row.get('总市值', 0)))),
                }
                
                # 确保有pre_close用于后续计算
                if 'pre_close' not in row and '昨收' in limit_up_df.columns:
                    row['pre_close'] = row.get('昨收', analysis['latest_price'] / 1.1)
                
                # 计算封板强度
                analysis['seal_strength'] = self.calculate_seal_strength(row)
                
                # 优先使用涨停板数据中的连板数（如果存在）
                # 先尝试从映射后的列名读取，如果没有则尝试原始列名
                consecutive_days_from_data = None
                if 'consecutive_days' in limit_up_df.columns:
                    consecutive_days_from_data = row.get('consecutive_days')
                elif '连板数' in limit_up_df.columns:
                    consecutive_days_from_data = row.get('连板数')
                
                if consecutive_days_from_data is not None and pd.notna(consecutive_days_from_data):
                    try:
                        consecutive_days_value = int(float(consecutive_days_from_data))
                        if consecutive_days_value > 0:
                            # 直接使用数据中的连板数
                            analysis['consecutive_days'] = consecutive_days_value
                            analysis['is_limit_up_today'] = True
                            analysis['total_limit_up_days'] = consecutive_days_value
                        else:
                            # 如果为0，尝试分析历史数据
                            try:
                                consecutive_info = self.analyze_consecutive_limit_up(symbol)
                                analysis['consecutive_days'] = consecutive_info.get('consecutive_days', 1)
                                analysis['is_limit_up_today'] = consecutive_info.get('is_limit_up_today', True)
                                analysis['total_limit_up_days'] = consecutive_info.get('total_limit_up_days', 1)
                            except Exception as e:
                                logger.warning(f"分析股票{symbol}连板失败，使用默认值: {e}")
                                analysis['consecutive_days'] = 1
                                analysis['is_limit_up_today'] = True
                                analysis['total_limit_up_days'] = 1
                    except (ValueError, TypeError):
                        # 如果转换失败，尝试分析历史数据
                        try:
                            consecutive_info = self.analyze_consecutive_limit_up(symbol)
                            analysis['consecutive_days'] = consecutive_info.get('consecutive_days', 1)
                            analysis['is_limit_up_today'] = consecutive_info.get('is_limit_up_today', True)
                            analysis['total_limit_up_days'] = consecutive_info.get('total_limit_up_days', 1)
                        except Exception as e:
                            logger.warning(f"分析股票{symbol}连板失败，使用默认值: {e}")
                            analysis['consecutive_days'] = 1
                            analysis['is_limit_up_today'] = True
                            analysis['total_limit_up_days'] = 1
                else:
                    # 如果数据中没有连板数字段，尝试分析历史数据
                    try:
                        consecutive_info = self.analyze_consecutive_limit_up(symbol)
                        analysis['consecutive_days'] = consecutive_info.get('consecutive_days', 1)
                        analysis['is_limit_up_today'] = consecutive_info.get('is_limit_up_today', True)
                        analysis['total_limit_up_days'] = consecutive_info.get('total_limit_up_days', 1)
                    except Exception as e:
                        logger.warning(f"分析股票{symbol}连板失败，使用默认值: {e}")
                        analysis['consecutive_days'] = 1
                        analysis['is_limit_up_today'] = True
                        analysis['total_limit_up_days'] = 1
                
                # 计算量比（简化处理，需要历史数据）
                analysis['volume_ratio'] = 1.0  # 默认值
                
                result_list.append(analysis)
            
            result_df = pd.DataFrame(result_list)
            
            # 按连板天数排序
            result_df = result_df.sort_values('consecutive_days', ascending=False)
            
            logger.info(f"完成涨停板分析，共{len(result_df)}只股票")
            return result_df
            
        except Exception as e:
            logger.error(f"分析涨停板股票池失败: {e}")
            return pd.DataFrame()
    
    def filter_by_strategy(self, analyzed_df: pd.DataFrame, strategy_config: Dict) -> pd.DataFrame:
        """
        根据策略筛选股票
        
        Args:
            analyzed_df: 分析后的股票DataFrame
            strategy_config: 策略配置字典
            
        Returns:
            筛选后的股票DataFrame
        """
        try:
            filtered_df = analyzed_df.copy()
            
            # 筛选连板天数
            filtered_df = filtered_df[
                filtered_df['consecutive_days'] >= MIN_CONSECUTIVE_DAYS
            ]
            
            # 筛选封板强度
            if 'seal_strength_min' in strategy_config:
                filtered_df = filtered_df[
                    filtered_df['seal_strength'] >= strategy_config['seal_strength_min']
                ]
            if 'seal_strength_max' in strategy_config:
                filtered_df = filtered_df[
                    filtered_df['seal_strength'] <= strategy_config['seal_strength_max']
                ]
            
            # 筛选换手率
            if 'turnover_rate_min' in strategy_config:
                filtered_df = filtered_df[
                    filtered_df['turnover_rate'] >= strategy_config['turnover_rate_min']
                ]
            if 'turnover_rate_max' in strategy_config:
                filtered_df = filtered_df[
                    filtered_df['turnover_rate'] <= strategy_config['turnover_rate_max']
                ]
            
            # 筛选市值
            if 'market_cap_min' in strategy_config:
                filtered_df = filtered_df[
                    filtered_df['market_cap'] >= strategy_config['market_cap_min'] * 100000000  # 转换为元
                ]
            if 'market_cap_max' in strategy_config:
                filtered_df = filtered_df[
                    filtered_df['market_cap'] <= strategy_config['market_cap_max'] * 100000000
                ]
            
            # 排除ST股票
            if strategy_config.get('exclude_st', False):
                filtered_df = filtered_df[
                    ~filtered_df['name'].str.contains('ST', na=False)
                ]
            
            logger.info(f"策略筛选后剩余{len(filtered_df)}只股票")
            return filtered_df
            
        except Exception as e:
            logger.error(f"策略筛选失败: {e}")
            return analyzed_df
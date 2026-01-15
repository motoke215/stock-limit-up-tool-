"""
早盘竞价打板工具
在9:20-9:24:50时间段，根据连板股票的竞价、概念和整体连板情况，筛选2-3支强势股
"""
import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, time
import logging
import time as time_module
from typing import List, Dict, Optional
import sys

# 设置控制台编码
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

from data_fetcher import DataFetcher
from limit_up_analyzer import LimitUpAnalyzer

logger = logging.getLogger(__name__)


class MorningAuctionAnalyzer:
    """早盘竞价分析器"""
    
    def __init__(self):
        self.data_fetcher = DataFetcher()
        self.analyzer = LimitUpAnalyzer(self.data_fetcher)
        
    def get_consecutive_limit_up_stocks(self) -> pd.DataFrame:
        """
        获取连板股票（至少2连板）
        """
        try:
            # 获取昨日涨停板数据
            yesterday = (datetime.now() - pd.Timedelta(days=1)).strftime("%Y%m%d")
            limit_up_df = ak.stock_zt_pool_em(date=yesterday)
            
            # 标准化列名
            column_mapping = {
                '代码': 'code',
                '名称': 'name',
                '连板数': 'consecutive_days',
            }
            
            for old_name, new_name in column_mapping.items():
                if old_name in limit_up_df.columns:
                    limit_up_df = limit_up_df.rename(columns={old_name: new_name})
            
            # 筛选至少2连板的股票
            if 'consecutive_days' in limit_up_df.columns:
                consecutive_df = limit_up_df[limit_up_df['consecutive_days'] >= 2].copy()
            else:
                # 如果没有连板数字段，尝试从"连板数"列读取
                if '连板数' in limit_up_df.columns:
                    limit_up_df['consecutive_days'] = pd.to_numeric(limit_up_df['连板数'], errors='coerce')
                    consecutive_df = limit_up_df[limit_up_df['consecutive_days'] >= 2].copy()
                else:
                    consecutive_df = limit_up_df.copy()
            
            logger.info(f"获取到{len(consecutive_df)}只连板股票（>=2连板）")
            return consecutive_df
            
        except Exception as e:
            logger.error(f"获取连板股票失败: {e}")
            return pd.DataFrame()
    
    def get_stock_concept(self, symbol: str) -> List[str]:
        """
        获取股票所属概念
        
        Args:
            symbol: 股票代码
            
        Returns:
            概念列表
        """
        try:
            # 方法1: 使用akshare的股票概念接口（更快）
            try:
                concept_df = ak.stock_individual_info_em(symbol=symbol)
                if not concept_df.empty and '概念' in concept_df.columns:
                    concepts_str = concept_df[concept_df['item'] == '概念'].iloc[0]['value'] if 'item' in concept_df.columns else ''
                    if concepts_str:
                        concepts = [c.strip() for c in str(concepts_str).split(';') if c.strip()]
                        return concepts[:5]  # 只返回前5个概念
            except:
                pass
            
            # 方法2: 从概念板块中查找（备用方法，较慢）
            try:
                concept_df = ak.stock_board_concept_name_em()
                concepts = []
                # 只检查前20个热门概念，提高速度
                for idx, row in concept_df.head(20).iterrows():
                    concept_name = row.get('板块名称', '')
                    try:
                        stocks_df = ak.stock_board_concept_cons_em(symbol=concept_name)
                        if '代码' in stocks_df.columns and symbol in stocks_df['代码'].values:
                            concepts.append(concept_name)
                            if len(concepts) >= 3:  # 最多返回3个概念
                                break
                    except:
                        continue
                return concepts
            except:
                pass
            
            return []
            
        except Exception as e:
            logger.warning(f"获取股票{symbol}概念失败: {e}")
            return []
    
    def get_auction_data(self, symbols: List[str]) -> pd.DataFrame:
        """
        获取竞价数据
        
        Args:
            symbols: 股票代码列表
            
        Returns:
            竞价数据DataFrame
        """
        try:
            # 方法1: 尝试获取实时行情（包含竞价信息）
            try:
                realtime_df = self.data_fetcher.get_realtime_quotes()
                
                # 筛选目标股票
                if 'code' in realtime_df.columns:
                    auction_df = realtime_df[realtime_df['code'].isin(symbols)].copy()
                elif '代码' in realtime_df.columns:
                    auction_df = realtime_df[realtime_df['代码'].isin(symbols)].copy()
                else:
                    auction_df = realtime_df[realtime_df.iloc[:, 0].isin(symbols)].copy()
                
                if not auction_df.empty:
                    return auction_df
            except Exception as e:
                logger.warning(f"获取实时行情失败，尝试其他方法: {e}")
            
            # 方法2: 直接从akshare获取实时行情
            try:
                realtime_df = ak.stock_zh_a_spot_em()
                
                # 标准化列名
                column_mapping = {
                    '代码': 'code',
                    '名称': 'name',
                    '最新价': 'latest_price',
                    '涨跌幅': 'change_pct',
                    '成交量': 'volume',
                    '成交额': 'turnover',
                    '换手率': 'turnover_rate',
                    '昨收': 'pre_close',
                }
                
                for old_name, new_name in column_mapping.items():
                    if old_name in realtime_df.columns:
                        realtime_df = realtime_df.rename(columns={old_name: new_name})
                
                # 筛选目标股票
                if 'code' in realtime_df.columns:
                    auction_df = realtime_df[realtime_df['code'].isin(symbols)].copy()
                else:
                    auction_df = realtime_df[realtime_df.iloc[:, 0].isin(symbols)].copy()
                
                return auction_df
                
            except Exception as e:
                logger.error(f"获取竞价数据失败: {e}")
                return pd.DataFrame()
            
        except Exception as e:
            logger.error(f"获取竞价数据失败: {e}")
            return pd.DataFrame()
    
    def calculate_auction_strength(self, row: pd.Series, pre_close: float) -> Dict:
        """
        计算竞价强度
        
        Args:
            row: 股票数据行
            pre_close: 前收盘价
            
        Returns:
            竞价强度分析结果
        """
        try:
            latest_price = float(row.get('latest_price', row.get('最新价', 0)))
            change_pct = float(row.get('change_pct', row.get('涨跌幅', 0)))
            volume = float(row.get('volume', row.get('成交量', 0)))
            turnover = float(row.get('turnover', row.get('成交额', 0)))
            
            # 计算竞价涨幅
            auction_change_pct = change_pct
            
            # 计算竞价强度（竞价涨幅 + 成交量强度）
            # 竞价涨幅权重70%，成交量强度权重30%
            volume_strength = min(volume / (pre_close * 1000000), 1.0) if pre_close > 0 else 0  # 简化处理
            auction_strength = auction_change_pct * 0.7 + volume_strength * 100 * 0.3
            
            # 判断竞价状态
            if auction_change_pct >= 9.5:
                auction_status = "强势涨停"
            elif auction_change_pct >= 7.0:
                auction_status = "强势高开"
            elif auction_change_pct >= 3.0:
                auction_status = "高开"
            elif auction_change_pct >= 0:
                auction_status = "平开"
            else:
                auction_status = "低开"
            
            return {
                'auction_change_pct': auction_change_pct,
                'auction_strength': auction_strength,
                'auction_status': auction_status,
                'auction_volume': volume,
                'auction_turnover': turnover
            }
            
        except Exception as e:
            logger.error(f"计算竞价强度失败: {e}")
            return {
                'auction_change_pct': 0,
                'auction_strength': 0,
                'auction_status': "未知",
                'auction_volume': 0,
                'auction_turnover': 0
            }
    
    def analyze_concept_hotness(self, concepts: List[str]) -> float:
        """
        分析概念热度
        
        Args:
            concepts: 概念列表
            
        Returns:
            概念热度分数（0-100）
        """
        if not concepts:
            return 0.0
        
        try:
            # 获取概念板块涨幅排行
            concept_board_df = ak.stock_board_concept_name_em()
            
            total_score = 0.0
            count = 0
            
            for concept in concepts:
                try:
                    # 查找概念涨幅
                    concept_info = concept_board_df[concept_board_df['板块名称'] == concept]
                    if not concept_info.empty:
                        # 这里简化处理，实际应该获取概念板块的涨幅
                        total_score += 50  # 默认分数
                        count += 1
                except:
                    continue
            
            return total_score / count if count > 0 else 0.0
            
        except Exception as e:
            logger.warning(f"分析概念热度失败: {e}")
            return 50.0  # 默认中等热度
    
    def calculate_comprehensive_score(self, row: pd.Series, auction_data: Dict, 
                                     concept_score: float, consecutive_days: int) -> float:
        """
        计算综合评分
        
        Args:
            row: 股票数据行
            auction_data: 竞价数据
            concept_score: 概念热度分数
            consecutive_days: 连板天数
            
        Returns:
            综合评分（0-100）
        """
        try:
            scores = {}
            
            # 1. 连板天数评分（30%）
            if consecutive_days >= 5:
                scores['consecutive'] = 100
            elif consecutive_days >= 4:
                scores['consecutive'] = 90
            elif consecutive_days >= 3:
                scores['consecutive'] = 80
            elif consecutive_days >= 2:
                scores['consecutive'] = 70
            else:
                scores['consecutive'] = 50
            
            # 2. 竞价强度评分（40%）
            auction_change = auction_data.get('auction_change_pct', 0)
            if auction_change >= 9.5:
                scores['auction'] = 100
            elif auction_change >= 7.0:
                scores['auction'] = 85
            elif auction_change >= 5.0:
                scores['auction'] = 70
            elif auction_change >= 3.0:
                scores['auction'] = 55
            elif auction_change >= 0:
                scores['auction'] = 40
            else:
                scores['auction'] = 20
            
            # 3. 概念热度评分（20%）
            scores['concept'] = concept_score
            
            # 4. 成交量强度评分（10%）
            volume = auction_data.get('auction_volume', 0)
            turnover_rate = row.get('turnover_rate', row.get('换手率', 0))
            if isinstance(turnover_rate, str):
                turnover_rate = float(turnover_rate.replace('%', '')) if '%' in str(turnover_rate) else 0
            
            if turnover_rate > 0:
                if turnover_rate > 20:
                    scores['volume'] = 30  # 换手率过高，可能抛压大
                elif turnover_rate > 10:
                    scores['volume'] = 70
                elif turnover_rate > 5:
                    scores['volume'] = 90
                else:
                    scores['volume'] = 100
            else:
                scores['volume'] = 50
            
            # 计算加权总分
            total_score = (
                scores['consecutive'] * 0.30 +
                scores['auction'] * 0.40 +
                scores['concept'] * 0.20 +
                scores['volume'] * 0.10
            )
            
            return total_score
            
        except Exception as e:
            logger.error(f"计算综合评分失败: {e}")
            return 0.0
    
    def analyze_and_recommend(self) -> List[Dict]:
        """
        分析并推荐2-3支强势股
        
        Returns:
            推荐股票列表
        """
        try:
            logger.info("=" * 80)
            logger.info("开始早盘竞价分析")
            logger.info("=" * 80)
            
            # 1. 获取连板股票
            logger.info("正在获取连板股票...")
            consecutive_df = self.get_consecutive_limit_up_stocks()
            
            if consecutive_df.empty:
                logger.warning("未找到连板股票")
                return []
            
            # 2. 获取股票代码列表
            if 'code' in consecutive_df.columns:
                symbols = consecutive_df['code'].tolist()
            elif '代码' in consecutive_df.columns:
                symbols = consecutive_df['代码'].tolist()
            else:
                symbols = consecutive_df.iloc[:, 1].tolist()  # 假设第二列是代码
            
            logger.info(f"找到{len(symbols)}只连板股票，开始分析...")
            
            # 3. 获取竞价数据
            logger.info("正在获取竞价数据...")
            auction_df = self.get_auction_data(symbols)
            
            if auction_df.empty:
                logger.warning("未获取到竞价数据")
                return []
            
            # 4. 分析每只股票
            results = []
            
            for idx, consecutive_row in consecutive_df.iterrows():
                symbol = str(consecutive_row.get('code', consecutive_row.get('代码', '')))
                name = str(consecutive_row.get('name', consecutive_row.get('名称', '')))
                consecutive_days = int(consecutive_row.get('consecutive_days', consecutive_row.get('连板数', 0)))
                
                # 查找对应的竞价数据
                auction_row = None
                if 'code' in auction_df.columns:
                    auction_rows = auction_df[auction_df['code'] == symbol]
                else:
                    auction_rows = auction_df[auction_df.iloc[:, 0] == symbol]
                
                if not auction_rows.empty:
                    auction_row = auction_rows.iloc[0]
                else:
                    continue
                
                # 获取前收盘价
                pre_close = float(auction_row.get('pre_close', auction_row.get('昨收', 0)))
                if pre_close == 0:
                    pre_close = float(auction_row.get('latest_price', 0)) / 1.1
                
                # 计算竞价强度
                auction_data = self.calculate_auction_strength(auction_row, pre_close)
                
                # 获取概念（简化处理，提高速度）
                # 在实际使用中，可以预先缓存概念数据
                concepts = []  # 暂时跳过概念获取，提高速度
                concept_score = 50.0  # 默认中等热度
                
                # 如果需要获取概念，取消下面的注释（但会显著降低速度）
                # concepts = self.get_stock_concept(symbol)
                # concept_score = self.analyze_concept_hotness(concepts)
                
                # 计算综合评分
                comprehensive_score = self.calculate_comprehensive_score(
                    auction_row, auction_data, concept_score, consecutive_days
                )
                
                results.append({
                    'code': symbol,
                    'name': name,
                    'consecutive_days': consecutive_days,
                    'auction_change_pct': auction_data['auction_change_pct'],
                    'auction_status': auction_data['auction_status'],
                    'auction_strength': auction_data['auction_strength'],
                    'concepts': concepts,
                    'concept_score': concept_score,
                    'comprehensive_score': comprehensive_score,
                    'latest_price': float(auction_row.get('latest_price', auction_row.get('最新价', 0))),
                    'pre_close': pre_close,
                })
            
            # 5. 按综合评分排序
            results.sort(key=lambda x: x['comprehensive_score'], reverse=True)
            
            # 6. 返回TOP 2-3
            recommended = results[:3]
            
            return recommended
            
        except Exception as e:
            logger.error(f"分析过程出错: {e}", exc_info=True)
            return []


def display_recommendations(recommended: List[Dict]):
    """显示推荐结果"""
    if not recommended:
        print("\n" + "=" * 80)
        print("未找到符合条件的强势股")
        print("=" * 80)
        return
    
    print("\n" + "=" * 80)
    print("早盘竞价强势股推荐（适合打板）".center(80))
    print("=" * 80)
    print(f"\n推荐时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"推荐数量: {len(recommended)}支\n")
    
    for idx, stock in enumerate(recommended, 1):
        print("-" * 80)
        print(f"[推荐 {idx}] {stock['code']} {stock['name']}")
        print(f"  连板天数: {stock['consecutive_days']}天")
        print(f"  竞价涨幅: {stock['auction_change_pct']:.2f}%")
        print(f"  竞价状态: {stock['auction_status']}")
        print(f"  竞价强度: {stock['auction_strength']:.2f}")
        print(f"  综合评分: {stock['comprehensive_score']:.1f}分")
        print(f"  当前价格: {stock['latest_price']:.2f}元")
        print(f"  前收盘价: {stock['pre_close']:.2f}元")
        if stock['concepts']:
            print(f"  所属概念: {', '.join(stock['concepts'][:3])}")  # 只显示前3个概念
        print("-" * 80)
    
    print("\n" + "=" * 80)
    print("风险提示: 股市有风险，投资需谨慎！以上推荐仅供参考，不构成投资建议。")
    print("=" * 80)


def run_auction_analysis():
    """运行竞价分析"""
    analyzer = MorningAuctionAnalyzer()
    recommended = analyzer.analyze_and_recommend()
    display_recommendations(recommended)
    return recommended


if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[logging.StreamHandler()]
    )
    
    # 检查当前时间是否在竞价时间段
    now = datetime.now()
    current_time = now.time()
    
    auction_start = time(9, 20)
    auction_end = time(9, 24, 50)
    
    if auction_start <= current_time <= auction_end:
        print(f"当前时间: {current_time.strftime('%H:%M:%S')}")
        print("正在竞价时间段，开始分析...")
        run_auction_analysis()
    else:
        print(f"当前时间: {current_time.strftime('%H:%M:%S')}")
        print(f"不在竞价时间段（9:20-9:24:50），当前无法获取竞价数据")
        print("提示: 请在交易日的9:20-9:24:50之间运行此工具")

"""
主程序入口
"""
import logging
import argparse
from datetime import datetime
import pandas as pd
import os
import sys

# 设置控制台编码为UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

from config import LOG_FILE, EXPORT_DIR, STRATEGY_CONFIG
from data_fetcher import DataFetcher
from limit_up_analyzer import LimitUpAnalyzer
from strategy import StrategyScorer, RiskAnalyzer
from monitor import LimitUpMonitor
from visualizer import Visualizer

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def analyze_once():
    """执行一次分析"""
    logger.info("=" * 50)
    logger.info("开始执行涨停板分析")
    logger.info("=" * 50)
    
    try:
        # 初始化组件
        data_fetcher = DataFetcher()
        analyzer = LimitUpAnalyzer(data_fetcher)
        scorer = StrategyScorer()
        risk_analyzer = RiskAnalyzer()
        visualizer = Visualizer()
        
        # 获取涨停板数据
        logger.info("正在获取涨停板数据...")
        limit_up_df = data_fetcher.get_limit_up_stocks()
        
        if limit_up_df.empty:
            logger.warning("未获取到涨停板数据")
            return
        
        logger.info(f"获取到{len(limit_up_df)}只涨停股票")
        
        # 分析涨停板
        logger.info("正在分析涨停板...")
        analyzed_df = analyzer.analyze_limit_up_pool(limit_up_df)
        
        # 先添加评分和风险分析（在筛选之前，这样可以看到所有股票）
        logger.info("正在计算策略评分...")
        scored_df = scorer.add_scores(analyzed_df)
        
        logger.info("正在分析风险...")
        analyzed_with_score = risk_analyzer.add_risk_analysis(scored_df)
        
        # 策略筛选
        logger.info("正在执行策略筛选...")
        filtered_df = analyzer.filter_by_strategy(analyzed_with_score, STRATEGY_CONFIG)
        
        # 使用筛选后的数据，如果为空则使用全部数据
        # 但为了显示所有股票的连板数，我们显示所有分析结果
        final_df = analyzed_with_score  # 显示所有股票，不进行筛选
        
        # 保存结果到Excel（可选）
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_path = os.path.join(EXPORT_DIR, f"limit_up_analysis_{timestamp}.xlsx")
        
        try:
            with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
                final_df.to_excel(writer, sheet_name='涨停板分析', index=False)
                
                # 创建汇总表
                if not final_df.empty:
                    summary_data = {
                        '统计项': [
                            '总涨停股票数',
                            '连板股票数(≥2天)',
                            '平均连板天数',
                            '平均策略评分',
                            '高风险股票数',
                            '中风险股票数',
                            '低风险股票数'
                        ],
                        '数值': [
                            len(final_df),
                            len(final_df[final_df['consecutive_days'] >= 2]) if 'consecutive_days' in final_df.columns else 0,
                            final_df['consecutive_days'].mean() if 'consecutive_days' in final_df.columns else 0,
                            final_df['strategy_score'].mean() if 'strategy_score' in final_df.columns else 0,
                            len(final_df[final_df['risk_level'] == '高']) if 'risk_level' in final_df.columns else 0,
                            len(final_df[final_df['risk_level'] == '中']) if 'risk_level' in final_df.columns else 0,
                            len(final_df[final_df['risk_level'] == '低']) if 'risk_level' in final_df.columns else 0
                        ]
                    }
                    summary_df = pd.DataFrame(summary_data)
                    summary_df.to_excel(writer, sheet_name='汇总统计', index=False)
            
            logger.info(f"结果已保存到: {excel_path}")
        except Exception as e:
            logger.warning(f"保存Excel失败: {e}")
        
        # 在控制台直接显示结果
        print("\n" + "=" * 100)
        print("A股涨停板分析结果".center(100))
        print("=" * 100)
        
        if final_df.empty:
            print("\n[警告] 未找到符合条件的股票")
            print("\n原始涨停股票列表:")
            if not analyzed_df.empty:
                print(f"\n共{len(analyzed_df)}只涨停股票:")
                for idx, row in analyzed_df.head(20).iterrows():
                    code = row.get('code', 'N/A')
                    name = row.get('name', 'N/A')
                    print(f"  {code} {name}")
        else:
            # 显示汇总信息
            print(f"\n[统计信息]")
            print(f"  总涨停股票数: {len(final_df)}")
            if 'consecutive_days' in final_df.columns:
                consecutive_count = len(final_df[final_df['consecutive_days'] >= 2])
                avg_days = final_df['consecutive_days'].mean()
                print(f"  连板股票数(>=2天): {consecutive_count}")
                print(f"  平均连板天数: {avg_days:.2f}")
            if 'strategy_score' in final_df.columns:
                avg_score = final_df['strategy_score'].mean()
                print(f"  平均策略评分: {avg_score:.2f}分")
            if 'risk_level' in final_df.columns:
                high_risk = len(final_df[final_df['risk_level'] == '高'])
                mid_risk = len(final_df[final_df['risk_level'] == '中'])
                low_risk = len(final_df[final_df['risk_level'] == '低'])
                print(f"  风险分布: 高风险{high_risk}只, 中风险{mid_risk}只, 低风险{low_risk}只")
            
            # 显示详细列表
            print("\n" + "-" * 100)
            print("[策略评分排名] TOP30")
            print("-" * 100)
            print(f"{'排名':<6} {'代码':<10} {'名称':<12} {'连板':<8} {'评分':<8} {'涨幅%':<8} {'换手%':<8} {'风险':<8}")
            print("-" * 100)
            
            top30 = final_df.head(30)
            for rank, (idx, row) in enumerate(top30.iterrows(), 1):
                code = str(row.get('code', 'N/A'))
                name = str(row.get('name', 'N/A'))[:10]
                consecutive = row.get('consecutive_days', 0)
                score = row.get('strategy_score', 0)
                change_pct = row.get('change_pct', 0)
                # 换手率数据可能已经是百分比形式，也可能不是，统一处理
                turnover_rate_raw = row.get('turnover_rate', 0)
                if turnover_rate_raw > 1:  # 如果大于1，说明已经是百分比形式
                    turnover_rate = turnover_rate_raw
                else:  # 如果小于1，说明是小数形式，需要乘以100
                    turnover_rate = turnover_rate_raw * 100
                risk = str(row.get('risk_level', 'N/A'))
                
                print(f"{rank:<6} {code:<10} {name:<12} {consecutive:<8.0f} {score:<8.1f} {change_pct:<8.2f} {turnover_rate:<8.2f} {risk:<8}")
            
            # 显示连板股票
            if 'consecutive_days' in final_df.columns:
                consecutive_stocks = final_df[final_df['consecutive_days'] >= 2]
                if not consecutive_stocks.empty:
                    print("\n" + "-" * 100)
                    print("[连板股票] >=2天")
                    print("-" * 100)
                    for idx, row in consecutive_stocks.iterrows():
                        code = str(row.get('code', 'N/A'))
                        name = str(row.get('name', 'N/A'))
                        days = row.get('consecutive_days', 0)
                        score = row.get('strategy_score', 0)
                        risk = str(row.get('risk_level', 'N/A'))
                        print(f"  {code} {name:12s} 连板{days:.0f}天  评分{score:.1f}分  风险{risk}")
        
        print("\n" + "=" * 100)
        logger.info("分析完成")
        
        return final_df
        
    except Exception as e:
        logger.error(f"分析过程出错: {e}", exc_info=True)
        raise


def monitor_mode():
    """监控模式"""
    logger.info("启动监控模式...")
    
    monitor = LimitUpMonitor()
    
    # 注册告警回调
    def alert_callback(alert_type, data):
        logger.info(f"告警 [{alert_type}]: {data}")
        # 这里可以添加邮件、微信等通知功能
    
    monitor.register_alert_callback(alert_callback)
    
    # 启动监控
    monitor.start()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='A股涨停板打板工具')
    parser.add_argument('--mode', type=str, default='analyze', 
                       choices=['analyze', 'monitor'],
                       help='运行模式: analyze(单次分析) 或 monitor(持续监控)')
    parser.add_argument('--export', type=str, default=None,
                       help='导出路径（可选）')
    
    args = parser.parse_args()
    
    if args.mode == 'analyze':
        analyze_once()
    elif args.mode == 'monitor':
        monitor_mode()


if __name__ == "__main__":
    main()
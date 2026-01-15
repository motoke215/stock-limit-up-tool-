"""
使用示例
"""
from main import analyze_once
from monitor import LimitUpMonitor
from data_fetcher import DataFetcher
from limit_up_analyzer import LimitUpAnalyzer
from strategy import StrategyScorer, RiskAnalyzer
import pandas as pd


def example_1_simple_analysis():
    """示例1: 简单分析"""
    print("=" * 60)
    print("示例1: 执行一次完整分析")
    print("=" * 60)
    
    result_df = analyze_once()
    
    if result_df is not None and not result_df.empty:
        print("\n前5名股票:")
        print(result_df.head(5)[['code', 'name', 'consecutive_days', 'strategy_score', 'risk_level']])
    else:
        print("未获取到数据")


def example_2_custom_analysis():
    """示例2: 自定义分析"""
    print("=" * 60)
    print("示例2: 自定义分析流程")
    print("=" * 60)
    
    # 初始化组件
    data_fetcher = DataFetcher()
    analyzer = LimitUpAnalyzer(data_fetcher)
    
    # 获取涨停板数据
    limit_up_df = data_fetcher.get_limit_up_stocks()
    print(f"获取到{len(limit_up_df)}只涨停股票")
    
    # 分析
    analyzed_df = analyzer.analyze_limit_up_pool(limit_up_df)
    
    # 筛选2连板以上的股票
    consecutive_df = analyzed_df[analyzed_df['consecutive_days'] >= 2]
    print(f"\n2连板以上股票: {len(consecutive_df)}只")
    
    if not consecutive_df.empty:
        print("\n连板股票列表:")
        for idx, row in consecutive_df.iterrows():
            print(f"{row['code']} {row['name']:10s} 连板{row['consecutive_days']}天")


def example_3_single_stock():
    """示例3: 分析单只股票"""
    print("=" * 60)
    print("示例3: 分析单只股票")
    print("=" * 60)
    
    symbol = "000001"  # 平安银行
    
    data_fetcher = DataFetcher()
    analyzer = LimitUpAnalyzer(data_fetcher)
    
    # 获取股票详情
    detail = data_fetcher.get_stock_detail(symbol)
    if detail:
        print(f"\n股票代码: {detail['code']}")
        print(f"股票名称: {detail['name']}")
        print(f"最新价: {detail['latest_price']}")
        print(f"涨跌幅: {detail['change_pct']:.2f}%")
    
    # 分析连板情况
    consecutive_info = analyzer.analyze_consecutive_limit_up(symbol)
    print(f"\n连板分析:")
    print(f"  连续涨停天数: {consecutive_info['consecutive_days']}")
    print(f"  今日是否涨停: {consecutive_info['is_limit_up_today']}")
    print(f"  总涨停天数: {consecutive_info['total_limit_up_days']}")


def example_4_monitor_with_callback():
    """示例4: 带回调的监控"""
    print("=" * 60)
    print("示例4: 启动监控（带自定义回调）")
    print("=" * 60)
    
    monitor = LimitUpMonitor()
    
    # 自定义告警回调
    def my_alert_callback(alert_type, data):
        print(f"\n[告警] 类型: {alert_type}")
        print(f"       数据: {data}")
        
        # 这里可以添加：
        # - 发送邮件
        # - 发送微信消息
        # - 写入数据库
        # - 等等
    
    monitor.register_alert_callback(my_alert_callback)
    
    # 执行一次更新（不启动定时任务）
    print("执行一次监控更新...")
    result = monitor.run_once()
    
    if result is not None:
        print(f"\n监控结果: 共{len(result)}只符合条件的股票")


def example_5_export_custom_format():
    """示例5: 自定义格式导出"""
    print("=" * 60)
    print("示例5: 自定义格式导出")
    print("=" * 60)
    
    result_df = analyze_once()
    
    if result_df is not None and not result_df.empty:
        # 只导出2连板以上的股票
        filtered = result_df[result_df['consecutive_days'] >= 2]
        
        # 保存为CSV
        csv_path = "exports/consecutive_stocks.csv"
        filtered.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print(f"\n已导出到: {csv_path}")
        
        # 打印简要信息
        print("\n导出内容预览:")
        print(filtered[['code', 'name', 'consecutive_days', 'strategy_score']].to_string())


if __name__ == "__main__":
    print("A股涨停板打板工具 - 使用示例\n")
    
    # 运行示例（取消注释你想要运行的示例）
    
    # example_1_simple_analysis()
    # example_2_custom_analysis()
    # example_3_single_stock()
    # example_4_monitor_with_callback()
    # example_5_export_custom_format()
    
    print("\n提示: 取消注释上面的示例函数来运行它们")
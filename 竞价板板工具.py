"""
早盘竞价打板工具 - 主程序
"""
import argparse
import sys
from datetime import datetime, time as dt_time
import logging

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


def main():
    parser = argparse.ArgumentParser(description='早盘竞价打板工具')
    parser.add_argument('--mode', type=str, default='once',
                       choices=['once', 'schedule', 'test'],
                       help='运行模式: once(单次运行) 或 schedule(定时任务) 或 test(测试模式，忽略时间限制)')
    
    args = parser.parse_args()
    
    if args.mode == 'once':
        # 单次运行
        current_time = datetime.now().time()
        auction_start = dt_time(9, 20)
        auction_end = dt_time(9, 24, 50)
        
        if auction_start <= current_time <= auction_end:
            print(f"当前时间: {current_time.strftime('%H:%M:%S')}")
            print("正在竞价时间段，开始分析...\n")
            run_auction_analysis()
        else:
            print(f"当前时间: {current_time.strftime('%H:%M:%S')}")
            print(f"⚠️  不在竞价时间段（9:20-9:24:50）")
            print("\n提示:")
            print("1. 请在交易日的9:20-9:24:50之间运行此工具")
            print("2. 或者使用 --mode schedule 启动定时任务模式")
            print("3. 或者使用 --mode test 进行测试（忽略时间限制）")
            print("4. 定时任务会在竞价时间段自动运行分析")
    
    elif args.mode == 'schedule':
        # 定时任务模式
        from morning_auction_scheduler import start_scheduler
        start_scheduler()
    
    elif args.mode == 'test':
        # 测试模式：忽略时间限制
        print("=" * 80)
        print("测试模式：忽略时间限制，开始分析...")
        print("=" * 80)
        print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        run_auction_analysis()


if __name__ == "__main__":
    main()

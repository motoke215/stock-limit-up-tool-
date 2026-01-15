"""
早盘竞价打板工具 - Web应用版本（手机端）
使用Flask创建Web服务，可在手机浏览器访问
"""
from flask import Flask, render_template, jsonify, request
from datetime import datetime, time as dt_time
import logging
import sys
import os

# 设置编码
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

from morning_auction_tool import MorningAuctionAnalyzer, display_recommendations

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False  # 支持中文JSON

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 全局分析器实例
analyzer = MorningAuctionAnalyzer()


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


# 缓存结果，避免频繁请求
cached_result = None
cache_time = None
CACHE_DURATION = 30  # 缓存30秒

@app.route('/api/analyze', methods=['GET', 'POST'])
def analyze():
    """分析接口"""
    global cached_result, cache_time
    
    try:
        # 检查时间
        current_time = datetime.now().time()
        auction_start = dt_time(9, 20)
        auction_end = dt_time(9, 24, 50)
        
        is_auction_time = auction_start <= current_time <= auction_end
        
        # 如果不在竞价时间段，返回提示
        if not is_auction_time:
            return jsonify({
                'success': False,
                'message': f'当前时间 {current_time.strftime("%H:%M:%S")} 不在竞价时间段（9:20-9:24:50）',
                'is_auction_time': False,
                'current_time': current_time.strftime('%H:%M:%S')
            })
        
        # 检查缓存
        now = datetime.now()
        if cached_result and cache_time:
            time_diff = (now - cache_time).total_seconds()
            if time_diff < CACHE_DURATION:
                # 返回缓存结果，但更新时间
                result = cached_result.copy()
                result['current_time'] = current_time.strftime('%H:%M:%S')
                result['cached'] = True
                return jsonify(result)
        
        # 执行分析
        logger.info("开始执行竞价分析...")
        recommended = analyzer.analyze_and_recommend()
        
        # 格式化结果
        results = []
        for stock in recommended:
            results.append({
                'code': stock['code'],
                'name': stock['name'],
                'consecutive_days': stock['consecutive_days'],
                'auction_change_pct': round(stock['auction_change_pct'], 2),
                'auction_status': stock['auction_status'],
                'auction_strength': round(stock['auction_strength'], 2),
                'comprehensive_score': round(stock['comprehensive_score'], 1),
                'latest_price': round(stock['latest_price'], 2),
                'pre_close': round(stock['pre_close'], 2),
                'concepts': stock.get('concepts', [])[:3]  # 只返回前3个概念
            })
        
        response_data = {
            'success': True,
            'is_auction_time': True,
            'current_time': current_time.strftime('%H:%M:%S'),
            'count': len(results),
            'stocks': results,
            'cached': False
        }
        
        # 更新缓存
        cached_result = response_data
        cache_time = now
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"分析失败: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'message': f'分析失败: {str(e)}'
        }), 500


@app.route('/api/status', methods=['GET'])
def status():
    """状态接口"""
    current_time = datetime.now().time()
    auction_start = dt_time(9, 20)
    auction_end = dt_time(9, 24, 50)
    is_auction_time = auction_start <= current_time <= auction_end
    
    return jsonify({
        'current_time': current_time.strftime('%H:%M:%S'),
        'is_auction_time': is_auction_time,
        'auction_start': '09:20:00',
        'auction_end': '09:24:50'
    })


if __name__ == '__main__':
    # 检查是否在云端环境（通过环境变量判断）
    port = int(os.environ.get('PORT', 5000))
    host = '0.0.0.0'  # 云端部署需要监听所有接口
    
    # 获取本机IP地址（仅本地运行时显示）
    if port == 5000:  # 默认端口，可能是本地运行
        import socket
        hostname = socket.gethostname()
        try:
            local_ip = socket.gethostbyname(hostname)
        except:
            local_ip = '127.0.0.1'
        
        print("\n" + "=" * 60)
        print("早盘竞价打板工具 - Web版（手机端）")
        print("=" * 60)
        print(f"\n服务已启动！")
        print(f"\n访问方式：")
        print(f"1. 电脑浏览器: http://127.0.0.1:{port}")
        print(f"2. 手机浏览器: http://{local_ip}:{port}")
        print(f"\n提示：")
        print(f"- 确保手机和电脑在同一WiFi网络")
        print(f"- 如果无法访问，请检查防火墙设置")
        print(f"- 按 Ctrl+C 停止服务")
        print("=" * 60 + "\n")
    else:
        # 云端环境
        print(f"\n服务已启动在端口 {port}")
        print("云端部署模式")
    
    # 运行Flask应用
    app.run(host=host, port=port, debug=False)

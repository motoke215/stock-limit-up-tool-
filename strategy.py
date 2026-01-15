"""
策略评分和筛选模块
"""
import pandas as pd
import numpy as np
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class StrategyScorer:
    """策略评分器"""
    
    def __init__(self):
        self.weights = {
            'consecutive_days': 0.30,  # 连板天数权重
            'seal_strength': 0.25,     # 封板强度权重
            'turnover_rate': 0.15,     # 换手率权重
            'volume_ratio': 0.15,      # 量比权重
            'market_cap': 0.10,        # 市值权重
            'change_pct': 0.05,        # 涨幅权重
        }
    
    def normalize_score(self, value: float, min_val: float, max_val: float) -> float:
        """
        归一化评分（0-1）
        """
        if max_val == min_val:
            return 0.5
        return (value - min_val) / (max_val - min_val)
    
    def calculate_score(self, row: pd.Series) -> float:
        """
        计算综合评分
        
        Args:
            row: 股票数据行
            
        Returns:
            综合评分（0-100）
        """
        try:
            scores = {}
            
            # 连板天数评分（连板越多越好，但也要考虑风险）
            consecutive_days = row.get('consecutive_days', 0)
            if consecutive_days >= 2:
                scores['consecutive_days'] = min(consecutive_days / 5.0, 1.0)  # 最多5连板满分
            else:
                scores['consecutive_days'] = 0
            
            # 封板强度评分（适中最好）
            seal_strength = row.get('seal_strength', 0)
            if 0.01 <= seal_strength <= 0.20:
                scores['seal_strength'] = 1.0
            elif seal_strength > 0.20:
                scores['seal_strength'] = max(0, 1.0 - (seal_strength - 0.20) * 2)
            else:
                scores['seal_strength'] = seal_strength / 0.01
            
            # 换手率评分（适中最好，1%-15%为佳）
            turnover_rate = row.get('turnover_rate', 0)
            if 0.01 <= turnover_rate <= 0.15:
                scores['turnover_rate'] = 1.0
            elif turnover_rate > 0.15:
                scores['turnover_rate'] = max(0, 1.0 - (turnover_rate - 0.15) * 2)
            else:
                scores['turnover_rate'] = turnover_rate / 0.01
            
            # 量比评分（1.5-5倍为佳）
            volume_ratio = row.get('volume_ratio', 1.0)
            if 1.5 <= volume_ratio <= 5.0:
                scores['volume_ratio'] = 1.0
            elif volume_ratio > 5.0:
                scores['volume_ratio'] = max(0, 1.0 - (volume_ratio - 5.0) / 10.0)
            else:
                scores['volume_ratio'] = volume_ratio / 1.5
            
            # 市值评分（中小市值更活跃）
            market_cap = row.get('market_cap', 0) / 100000000  # 转换为亿元
            if 20 <= market_cap <= 200:
                scores['market_cap'] = 1.0
            elif market_cap < 20:
                scores['market_cap'] = market_cap / 20.0
            else:
                scores['market_cap'] = max(0, 1.0 - (market_cap - 200) / 500.0)
            
            # 涨幅评分（涨停为满分）
            change_pct = row.get('change_pct', 0)
            if change_pct >= 9.5:  # 接近涨停
                scores['change_pct'] = 1.0
            else:
                scores['change_pct'] = change_pct / 9.5
            
            # 计算加权总分
            total_score = sum(scores[key] * self.weights[key] for key in self.weights)
            
            return total_score * 100  # 转换为0-100分
            
        except Exception as e:
            logger.error(f"计算评分失败: {e}")
            return 0.0
    
    def add_scores(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        为DataFrame添加评分列
        
        Args:
            df: 股票DataFrame
            
        Returns:
            添加评分后的DataFrame
        """
        try:
            df = df.copy()
            df['strategy_score'] = df.apply(self.calculate_score, axis=1)
            df = df.sort_values('strategy_score', ascending=False)
            return df
        except Exception as e:
            logger.error(f"添加评分失败: {e}")
            return df


class RiskAnalyzer:
    """风险分析器"""
    
    def analyze_risk(self, row: pd.Series) -> Dict:
        """
        分析股票风险
        
        Returns:
            风险分析结果
        """
        risk_level = "低"
        risk_factors = []
        
        # 连板天数风险
        consecutive_days = row.get('consecutive_days', 0)
        if consecutive_days >= 5:
            risk_level = "高"
            risk_factors.append(f"连续{consecutive_days}天涨停，风险较高")
        elif consecutive_days >= 3:
            risk_level = "中"
            risk_factors.append(f"连续{consecutive_days}天涨停")
        
        # 换手率风险
        turnover_rate = row.get('turnover_rate', 0)
        if turnover_rate > 0.25:
            risk_level = "高" if risk_level == "低" else risk_level
            risk_factors.append(f"换手率{turnover_rate*100:.2f}%过高")
        
        # 封板强度风险
        seal_strength = row.get('seal_strength', 0)
        if seal_strength < 0.005:
            risk_level = "高" if risk_level == "低" else risk_level
            risk_factors.append("封板强度较弱，可能开板")
        
        # ST股票风险
        name = str(row.get('name', ''))
        if 'ST' in name:
            risk_level = "高"
            risk_factors.append("ST股票，风险极高")
        
        return {
            'risk_level': risk_level,
            'risk_factors': risk_factors
        }
    
    def add_risk_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        为DataFrame添加风险分析
        
        Args:
            df: 股票DataFrame
            
        Returns:
            添加风险分析后的DataFrame
        """
        try:
            df = df.copy()
            risk_data = df.apply(self.analyze_risk, axis=1)
            df['risk_level'] = risk_data.apply(lambda x: x['risk_level'])
            df['risk_factors'] = risk_data.apply(lambda x: ', '.join(x['risk_factors']) if x['risk_factors'] else '无')
            return df
        except Exception as e:
            logger.error(f"添加风险分析失败: {e}")
            return df
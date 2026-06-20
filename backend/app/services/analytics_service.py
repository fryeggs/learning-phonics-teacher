# -*- coding: utf-8 -*-
"""
学习分析服务
提供学习数据分析和统计功能
"""

from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Dict, Any
from datetime import datetime, timedelta
from ..models.learning_record import LearningRecord
from ..models.character import Character
from ..models.user import User

class AnalyticsService:
    """学习分析服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_learning_curve(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        """
        获取用户学习曲线数据
        
        Args:
            user_id: 用户ID
            days: 分析天数
            
        Returns:
            学习曲线数据
        """
        start_date = datetime.now() - timedelta(days=days)
        
        # 查询学习记录
        records = self.db.query(LearningRecord).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.created_at >= start_date
            )
        ).order_by(LearningRecord.created_at.asc()).all()
        
        # 按日期分组统计
        daily_data = {}
        cumulative_learned = 0
        
        for record in records:
            date = record.created_at.strftime('%Y-%m-%d')
            
            if date not in daily_data:
                daily_data[date] = {
                    "new_characters": 0,
                    "review_sessions": 0,
                    "accuracy": 0,
                    "total_attempts": 0,
                    "correct_attempts": 0
                }
            
            daily_data[date]["total_attempts"] += record.total_attempts
            daily_data[date]["correct_attempts"] += record.correct_count
            
            if record.mastery_level == 'learning':
                daily_data[date]["new_characters"] += 1
            else:
                daily_data[date]["review_sessions"] += 1
        
        # 计算准确率和累计学习数
        curve_data = []
        for date, data in sorted(daily_data.items()):
            if data["total_attempts"] > 0:
                data["accuracy"] = (data["correct_attempts"] / data["total_attempts"]) * 100
            
            cumulative_learned += data["new_characters"]
            
            curve_data.append({
                "date": date,
                "new_characters": data["new_characters"],
                "review_sessions": data["review_sessions"],
                "accuracy": round(data["accuracy"], 2),
                "cumulative_learned": cumulative_learned
            })
        
        return {
            "period_days": days,
            "curve_data": curve_data,
            "summary": {
                "total_new_characters": cumulative_learned,
                "average_accuracy": sum(d["accuracy"] for d in curve_data) / len(curve_data) if curve_data else 0,
                "most_productive_day": max(curve_data, key=lambda x: x["new_characters"])["date"] if curve_data else None
            }
        }
    
    def get_difficulty_analysis(self, user_id: int) -> Dict[str, Any]:
        """
        分析用户对不同难度汉字的掌握情况
        """
        # 查询用户学习记录并关联汉字信息
        records = self.db.query(LearningRecord, Character).join(
            Character, LearningRecord.character_id == Character.id
        ).filter(LearningRecord.user_id == user_id).all()
        
        # 按难度分组统计
        difficulty_stats = {}
        for i in range(1, 11):  # 难度1-10
            difficulty_stats[i] = {
                "total_characters": 0,
                "mastered": 0,
                "learning": 0,
                "forgotten": 0,
                "average_attempts": 0,
                "average_accuracy": 0
            }
        
        for record, character in records:
            difficulty = character.difficulty
            if difficulty in difficulty_stats:
                difficulty_stats[difficulty]["total_characters"] += 1
                
                if record.mastery_level == 'mastered':
                    difficulty_stats[difficulty]["mastered"] += 1
                elif record.mastery_level in ['learning', 'reviewing']:
                    difficulty_stats[difficulty]["learning"] += 1
                elif record.mastery_level == 'forgotten':
                    difficulty_stats[difficulty]["forgotten"] += 1
                
                difficulty_stats[difficulty]["average_attempts"] += record.total_attempts
                if record.total_attempts > 0:
                    difficulty_stats[difficulty]["average_accuracy"] += (record.correct_count / record.total_attempts) * 100
        
        # 计算平均值
        for difficulty, stats in difficulty_stats.items():
            if stats["total_characters"] > 0:
                stats["average_attempts"] = round(stats["average_attempts"] / stats["total_characters"], 2)
                stats["average_accuracy"] = round(stats["average_accuracy"] / stats["total_characters"], 2)
                stats["mastery_rate"] = round((stats["mastered"] / stats["total_characters"]) * 100, 2)
        
        return {
            "difficulty_breakdown": difficulty_stats,
            "insights": self._generate_difficulty_insights(difficulty_stats)
        }
    
    def get_learning_patterns(self, user_id: int) -> Dict[str, Any]:
        """
        分析用户学习模式和习惯
        """
        # 查询最近30天的学习记录
        thirty_days_ago = datetime.now() - timedelta(days=30)
        records = self.db.query(LearningRecord).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.last_studied >= thirty_days_ago
            )
        ).all()
        
        # 分析学习时间模式
        hour_stats = {i: 0 for i in range(24)}
        weekday_stats = {i: 0 for i in range(7)}  # 0=Monday, 6=Sunday
        
        for record in records:
            if record.last_studied:
                hour = record.last_studied.hour
                weekday = record.last_studied.weekday()
                hour_stats[hour] += 1
                weekday_stats[weekday] += 1
        
        # 找出最活跃的时间段
        most_active_hour = max(hour_stats, key=hour_stats.get)
        most_active_weekday = max(weekday_stats, key=weekday_stats.get)
        
        weekday_names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        
        # 分析学习效率模式
        efficiency_by_hour = {}
        for record in records:
            if record.last_studied and record.total_attempts > 0:
                hour = record.last_studied.hour
                if hour not in efficiency_by_hour:
                    efficiency_by_hour[hour] = []
                
                accuracy = (record.correct_count / record.total_attempts) * 100
                efficiency_by_hour[hour].append(accuracy)
        
        # 计算每小时平均效率
        avg_efficiency_by_hour = {}
        for hour, accuracies in efficiency_by_hour.items():
            avg_efficiency_by_hour[hour] = sum(accuracies) / len(accuracies)
        
        most_efficient_hour = max(avg_efficiency_by_hour, key=avg_efficiency_by_hour.get) if avg_efficiency_by_hour else None
        
        return {
            "time_patterns": {
                "hour_distribution": hour_stats,
                "weekday_distribution": weekday_stats,
                "most_active_hour": most_active_hour,
                "most_active_weekday": weekday_names[most_active_weekday],
                "most_efficient_hour": most_efficient_hour
            },
            "learning_habits": {
                "total_sessions": len(records),
                "average_session_length": self._calculate_avg_session_length(records),
                "consistency_score": self._calculate_consistency_score(records)
            },
            "recommendations": self._generate_pattern_recommendations(hour_stats, avg_efficiency_by_hour)
        }
    
    def _generate_difficulty_insights(self, difficulty_stats: Dict) -> List[str]:
        """生成难度分析洞察"""
        insights = []
        
        # 找出掌握率最高和最低的难度
        mastery_rates = {d: stats["mastery_rate"] for d, stats in difficulty_stats.items() if stats["total_characters"] > 0}
        
        if mastery_rates:
            best_difficulty = max(mastery_rates, key=mastery_rates.get)
            worst_difficulty = min(mastery_rates, key=mastery_rates.get)
            
            insights.append(f"您在难度{best_difficulty}的汉字上表现最好，掌握率达到{mastery_rates[best_difficulty]:.1f}%")
            
            if mastery_rates[worst_difficulty] < 50:
                insights.append(f"难度{worst_difficulty}的汉字需要加强练习，当前掌握率仅{mastery_rates[worst_difficulty]:.1f}%")
        
        return insights
    
    def _calculate_avg_session_length(self, records: List[LearningRecord]) -> float:
        """计算平均学习会话长度"""
        if not records:
            return 0
        
        # 简化计算：基于学习记录数量估算
        return len(records) / 30  # 假设30天内的平均每日学习量
    
    def _calculate_consistency_score(self, records: List[LearningRecord]) -> float:
        """计算学习一致性分数"""
        if not records:
            return 0
        
        # 计算学习天数的分布
        study_dates = set()
        for record in records:
            if record.last_studied:
                study_dates.add(record.last_studied.date())
        
        # 一致性分数 = 学习天数 / 总天数 * 100
        total_days = 30
        consistency = (len(study_dates) / total_days) * 100
        
        return min(100, consistency)
    
    def _generate_pattern_recommendations(self, hour_stats: Dict, efficiency_stats: Dict) -> List[str]:
        """生成学习模式建议"""
        recommendations = []
        
        if efficiency_stats:
            best_hour = max(efficiency_stats, key=efficiency_stats.get)
            recommendations.append(f"建议在{best_hour}点学习，这是您效率最高的时间段")
        
        # 分析学习频率
        total_sessions = sum(hour_stats.values())
        if total_sessions < 20:
            recommendations.append("建议增加学习频率，每天至少学习一次")
        
        return recommendations

"""智能推荐引擎 - Recommender Engine

综合天气、球场、队友时间，推荐最佳选项。
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import json

from .court_finder import CourtFinder, TennisCourt
from .weather import WeatherChecker
from .calendar import CalendarCoordinator, TimeSlot


@dataclass
class TennisRecommendation:
    """网球推荐选项"""
    rank: int
    court: Dict
    time_slot: Dict
    weather: Dict
    team_availability: Dict
    score: float
    reasoning: str
    
    def to_dict(self) -> Dict:
        return {
            "rank": self.rank,
            "court": self.court,
            "time_slot": self.time_slot,
            "weather": self.weather,
            "team_availability": self.team_availability,
            "score": round(self.score, 2),
            "reasoning": self.reasoning
        }


class TennisRecommender:
    """网球推荐引擎"""
    
    def __init__(self):
        self.court_finder = CourtFinder()
        self.weather = WeatherChecker()  # 重命名为 weather 以匹配测试
        self.calendar = CalendarCoordinator()
        self.calendar.load_default_team()
    
    def _calculate_court_score(self, court: TennisCourt, 
                               max_price: float = 50.0) -> float:
        """计算球场得分"""
        score = 0.0
        
        # 评分 (0-25分)
        score += min(court.rating * 5, 25)
        
        # 价格（越便宜越好）(0-25分)
        price_score = max(0, (max_price - court.price_per_hour) / max_price * 25)
        score += price_score
        
        # 距离（越近越好）(0-25分)
        if court.distance_km <= 2:
            score += 25
        elif court.distance_km <= 5:
            score += 20
        elif court.distance_km <= 10:
            score += 10
        else:
            score += 5
        
        # 设施 (0-25分)
        facility_score = len(court.facilities) * 3
        score += min(facility_score, 25)
        
        return score
    
    def _calculate_time_score(self, slot: TimeSlot,
                              weather_forecast: Dict) -> float:
        """计算时间段得分"""
        score = 0.0
        
        # 人数（越多越好）(0-40分)
        score += min(slot.member_count * 10, 40)
        
        # 天气 (0-40分)
        if weather_forecast.get("is_playable", False):
            score += 40
        elif not weather_forecast.get("is_rainy", True):
            score += 25
        else:
            score += 5
        
        # 时间偏好 (0-20分)
        hour = slot.start_time.hour
        is_weekend = slot.start_time.weekday() >= 5
        
        if is_weekend and 8 <= hour <= 12:
            score += 20  # 周末早上最受欢迎
        elif not is_weekend and 18 <= hour <= 21:
            score += 15  # 工作日晚间
        elif 14 <= hour <= 17:
            score += 10  # 下午
        else:
            score += 5
        
        return score
    
    def _calculate_weather_score(self, weather: Dict) -> float:
        """计算天气得分"""
        score = 0.0
        
        # 温度舒适度 (0-30分)
        temp = weather.get("temperature_c", 20)
        if 15 <= temp <= 25:
            score += 30
        elif 10 <= temp <= 30:
            score += 20
        else:
            score += 10
        
        # 降雨概率 (0-40分)
        if not weather.get("is_rainy", True):
            score += 40
        elif not weather.get("is_heavy_rain", True):
            score += 15
        
        # 风速 (0-30分)
        wind = weather.get("wind_speed_kmh", 0)
        if wind < 10:
            score += 30
        elif wind < 20:
            score += 20
        elif wind < 30:
            score += 10
        
        return score
    
    def generate_recommendations(self,
                                 postcode: str,
                                 date: datetime,
                                 radius_km: float = 5.0,
                                 duration_hours: int = 2,
                                 top_n: int = 3) -> List[TennisRecommendation]:
        """
        生成推荐列表
        
        Args:
            postcode: 邮编
            date: 日期
            radius_km: 搜索半径
            duration_hours: 打球时长
            top_n: 返回前 N 个推荐
            
        Returns:
            推荐列表
        """
        # 1. 搜索球场
        courts = self.court_finder.search_by_postcode(postcode, radius_km)
        if not courts:
            return []
        
        # 2. 获取天气
        weather_forecasts = self.weather.get_forecast(days=7)
        date_weather = {f.datetime.hour: f for f in weather_forecasts 
                       if f.datetime.date() == date.date()}
        
        # 3. 获取队友共同时间
        common_slots = self.calendar.find_common_slots(date, duration_hours)
        if not common_slots:
            return []
        
        # 4. 组合所有可能选项并评分
        all_options = []
        
        for court in courts[:5]:  # 只考虑前5个最近的球场
            court_score = self._calculate_court_score(court)
            
            for slot in common_slots[:8]:  # 只考虑前8个时间档
                # 获取该时段的天气
                start_hour = slot.start_time.hour
                weather = date_weather.get(start_hour)
                
                weather_dict = weather.to_dict() if weather else {"is_playable": True}
                weather_score = self._calculate_weather_score(weather_dict)
                time_score = self._calculate_time_score(slot, weather_dict)
                
                # 总评分 (各项权重可调整)
                total_score = (court_score * 0.3 + 
                              time_score * 0.4 + 
                              weather_score * 0.3)
                
                # 生成推荐理由
                reasoning_parts = []
                if court.rating >= 4.5:
                    reasoning_parts.append(f"高评分球场 ({court.rating}⭐)")
                if court.distance_km <= 3:
                    reasoning_parts.append(f"距离近 ({court.distance_km}km)")
                if slot.member_count >= 3:
                    reasoning_parts.append(f"{slot.member_count}人可参加")
                if weather and weather.is_playable:
                    reasoning_parts.append("天气良好")
                elif court.indoor:
                    reasoning_parts.append("室内球场，不受天气影响")
                
                reasoning = "；".join(reasoning_parts) if reasoning_parts else "综合条件较好"
                
                # 生成球场可用时段（模拟）
                court.available_slots = self.court_finder.generate_mock_availability(
                    court, date, duration_hours
                )
                
                option = TennisRecommendation(
                    rank=0,  # 稍后设置
                    court=court.to_dict(),
                    time_slot=slot.to_dict(),
                    weather=weather_dict,
                    team_availability={
                        "available": slot.available_members,
                        "unavailable": slot.unavailable_members,
                        "count": slot.member_count
                    },
                    score=total_score,
                    reasoning=reasoning
                )
                all_options.append(option)
        
        # 5. 排序并返回前 N
        all_options.sort(key=lambda x: x.score, reverse=True)
        
        for i, option in enumerate(all_options[:top_n], 1):
            option.rank = i
        
        return all_options[:top_n]
    
    def get_quick_recommendation(self, postcode: str, 
                                  date_str: str) -> Dict:
        """快速推荐 - 返回最佳选项"""
        date = datetime.fromisoformat(date_str)
        recommendations = self.generate_recommendations(postcode, date)
        
        if not recommendations:
            return {"error": "未找到合适的推荐"}
        
        return {
            "best_option": recommendations[0].to_dict(),
            "alternatives": [r.to_dict() for r in recommendations[1:3]],
            "summary": {
                "total_courts_found": len(self.court_finder.search_by_postcode(postcode, 5)),
                "team_size": len(self.calendar.team_members),
                "date": date_str
            }
        }
    
    def explain_recommendation(self, recommendation: TennisRecommendation) -> str:
        """生成推荐解释文本"""
        court = recommendation.court
        time_slot = recommendation.time_slot
        
        text = f"推荐 #{recommendation.rank}\n"
        text += f"🏟️ 球场: {court['name']}\n"
        text += f"📍 地址: {court['address']}\n"
        text += f"🚗 距离: {court['distance_km']}km\n"
        text += f"💰 价格: £{court['price_per_hour']}/小时\n"
        text += f"⭐ 评分: {court['rating']}/5\n"
        text += f"\n🕐 时间: {time_slot['start_time'][11:16]} - {time_slot['end_time'][11:16]}\n"
        text += f"👥 队友: {', '.join(recommendation.team_availability['available'])}\n"
        text += f"🌤️ 天气: {recommendation.weather.get('weather_description', '良好')}\n"
        text += f"\n💡 推荐理由: {recommendation.reasoning}\n"
        text += f"📊 综合评分: {recommendation.score:.1f}/100\n"
        
        return text


# 便捷函数
def recommend(postcode: str, date_str: str, radius_km: float = 5.0) -> Dict:
    """便捷函数：获取推荐"""
    recommender = TennisRecommender()
    date = datetime.fromisoformat(date_str)
    recommendations = recommender.generate_recommendations(
        postcode, date, radius_km
    )
    return {
        "recommendations": [r.to_dict() for r in recommendations],
        "postcode": postcode,
        "date": date_str
    }


if __name__ == "__main__":
    # 测试
    recommender = TennisRecommender()
    
    tomorrow = datetime.now() + timedelta(days=1)
    postcode = "SW19 7HX"
    
    print("=== 生成推荐 ===")
    print(f"邮编: {postcode}")
    print(f"日期: {tomorrow.date()}")
    print()
    
    recommendations = recommender.generate_recommendations(postcode, tomorrow)
    
    for rec in recommendations:
        print(recommender.explain_recommendation(rec))
        print("-" * 50)

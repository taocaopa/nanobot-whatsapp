"""Tennis Agent 主控制器

整合所有模块，提供统一的 Tennis Agent 接口。
"""

from typing import List, Dict, Optional
from datetime import datetime, timedelta
import json

from .court_finder import CourtFinder
from .weather import WeatherChecker
from .calendar import CalendarCoordinator
from .recommender import TennisRecommender
from .booking import BookingSystem, Booking


class TennisAgent:
    """
    Tennis Agent - 你的 AI 球场管家
    
    功能：
    - 🎾 球场搜索：输入邮编 + 半径，返回可用球场列表
    - 🌤️ 天气检查：自动过滤雨天/恶劣天气时段
    - 👥 队友协调：查询队友日历忙闲，找出共同可用时间
    - 📅 智能推荐：综合天气+球场+队友时间，推荐最佳 3 个选项
    - ✅ 一键预订：选好后 agent 自动完成预订流程
    """
    
    def __init__(self, mock_booking: bool = True):
        """
        初始化 Tennis Agent
        
        Args:
            mock_booking: 是否使用模拟预订（True=演示模式，False=真实预订）
        """
        self.court_finder = CourtFinder()
        self.weather = WeatherChecker()
        self.calendar = CalendarCoordinator()
        self.recommender = TennisRecommender()
        self.booking = BookingSystem(mock_mode=mock_booking)
        
        # 加载默认球队
        self.calendar.load_default_team()
        
        print("🎾 Tennis Agent 已初始化")
    
    # ==================== P0 核心功能 ====================
    
    def search_courts(self, postcode: str, radius_km: float = 5.0, **filters) -> List[Dict]:
        """
        🎾 球场搜索
        
        Args:
            postcode: 邮编（如 SW19 7HX）
            radius_km: 搜索半径（公里）
            **filters: 过滤条件
                - indoor_only: bool 仅室内球场
                - max_price: float 最高价格
                - surface_type: str 场地类型
                - min_rating: float 最低评分
        """
        courts = self.court_finder.search_by_criteria(
            postcode=postcode,
            radius_km=radius_km,
            **filters
        )
        return [court.to_dict() for court in courts]
    
    def check_weather(self, date_str: str, lat: float = 51.5074, lon: float = -0.1278) -> Dict:
        """
        🌤️ 天气检查
        
        Args:
            date_str: 日期 (YYYY-MM-DD)
            lat: 纬度
            lon: 经度
        """
        date = datetime.fromisoformat(date_str)
        self.weather.lat = lat
        self.weather.lon = lon
        
        return {
            "summary": self.weather.get_weather_summary(date),
            "playable_hours": self.weather.check_playable_hours(date)
        }
    
    def check_team_availability(self, date_str: str, duration_hours: int = 2) -> List[Dict]:
        """
        👥 队友协调 - 查询共同可用时间
        
        Args:
            date_str: 日期 (YYYY-MM-DD)
            duration_hours: 需要的连续时长
        """
        date = datetime.fromisoformat(date_str)
        slots = self.calendar.find_common_slots(date, duration_hours)
        return [slot.to_dict() for slot in slots[:8]]
    
    def get_recommendations(self, postcode: str, date_str: str, 
                           radius_km: float = 5.0) -> List[Dict]:
        """
        📅 智能推荐 - 综合天气+球场+队友时间
        
        Args:
            postcode: 邮编
            date_str: 日期 (YYYY-MM-DD)
            radius_km: 搜索半径
            
        Returns:
            前 3 个最佳推荐
        """
        date = datetime.fromisoformat(date_str)
        recommendations = self.recommender.generate_recommendations(
            postcode=postcode,
            date=date,
            radius_km=radius_km,
            top_n=3
        )
        return [r.to_dict() for r in recommendations]
    
    def book(self, court_id: str, court_name: str, user_email: str,
             date_str: str, start_time: str, duration_hours: int,
             price_per_hour: float, players: List[str]) -> Dict:
        """
        ✅ 一键预订
        
        Args:
            court_id: 球场 ID
            court_name: 球场名称
            user_email: 预订人邮箱
            date_str: 日期 (YYYY-MM-DD)
            start_time: 开始时间 (HH:MM)
            duration_hours: 时长
            price_per_hour: 每小时价格
            players: 参与球员
        """
        booking = self.booking.create_booking(
            court_id=court_id,
            court_name=court_name,
            user_email=user_email,
            date=date_str,
            start_time=start_time,
            duration_hours=duration_hours,
            price_per_hour=price_per_hour,
            players=players
        )
        return {
            "booking": booking.to_dict(),
            "confirmation": self.booking.generate_booking_confirmation(booking.id),
            "calendar_invite": self.booking.generate_calendar_invite(booking.id)
        }
    
    # ==================== 工作流 ====================
    
    def find_and_book(self, postcode: str, date_str: str, 
                     user_email: str, radius_km: float = 5.0) -> Dict:
        """
        完整工作流：搜索 → 推荐 → 预订
        
        Args:
            postcode: 邮编
            date_str: 日期
            user_email: 预订人邮箱
            radius_km: 搜索半径
        """
        print(f"\n🔍 步骤 1: 搜索球场 ({postcode}, {radius_km}km)")
        courts = self.search_courts(postcode, radius_km)
        print(f"   找到 {len(courts)} 个球场")
        
        print(f"\n🌤️ 步骤 2: 检查天气 ({date_str})")
        weather = self.check_weather(date_str)
        print(f"   {weather['summary']['recommendation']}")
        
        print(f"\n👥 步骤 3: 查询队友可用时间")
        team_slots = self.check_team_availability(date_str)
        print(f"   找到 {len(team_slots)} 个共同时间档")
        
        print(f"\n📅 步骤 4: 生成智能推荐")
        recommendations = self.get_recommendations(postcode, date_str, radius_km)
        
        if not recommendations:
            return {"error": "未找到合适的推荐"}
        
        best = recommendations[0]
        print(f"   最佳推荐: {best['court']['name']} {best['time_slot']['start_time'][11:16]}")
        print(f"   理由: {best['reasoning']}")
        
        # 返回结果，等待用户确认
        return {
            "recommendations": recommendations,
            "suggested_booking": {
                "court_id": best['court']['id'],
                "court_name": best['court']['name'],
                "date": date_str,
                "start_time": best['time_slot']['start_time'][11:16],
                "duration_hours": 2,
                "price_per_hour": best['court']['price_per_hour'],
                "players": best['team_availability']['available']
            },
            "next_step": "confirm_booking"
        }
    
    def confirm_and_book(self, suggestion: Dict, user_email: str) -> Dict:
        """确认并执行预订"""
        print(f"\n✅ 步骤 5: 执行预订")
        
        result = self.book(
            court_id=suggestion['court_id'],
            court_name=suggestion['court_name'],
            user_email=user_email,
            date_str=suggestion['date'],
            start_time=suggestion['start_time'],
            duration_hours=suggestion['duration_hours'],
            price_per_hour=suggestion['price_per_hour'],
            players=suggestion['players']
        )
        
        print(f"   预订成功！预订号: {result['booking']['id']}")
        
        return result
    
    # ==================== P1 加分功能 ====================
    
    def get_match_level_recommendation(self, skill_level: str) -> List[Dict]:
        """
        🎯 Match Level 匹配
        
        根据球员水平推荐场地
        """
        level_filters = {
            "beginner": {"max_price": 15, "min_rating": 4.0},
            "intermediate": {"max_price": 25, "min_rating": 4.2},
            "advanced": {"max_price": 50, "min_rating": 4.5},
            "pro": {"min_rating": 4.7}
        }
        
        return level_filters.get(skill_level, {})
    
    def set_weather_alert(self, booking_id: str, alert_hours_before: int = 2) -> Dict:
        """
        ⏰ 智能提醒 - 开场前检查天气
        
        （模拟功能，实际应用需要 cron job）
        """
        booking = self.booking.get_booking(booking_id)
        if not booking:
            return {"error": "预订不存在"}
        
        # 模拟检查
        from datetime import datetime
        booking_date = datetime.strptime(booking.date, "%Y-%m-%d")
        weather_check = self.check_weather(booking.date)
        
        if weather_check['summary']['will_rain']:
            return {
                "alert": True,
                "message": f"⚠️ 警告：预订日期 {booking.date} 可能下雨，请考虑取消或改期",
                "booking_id": booking_id,
                "suggested_action": "cancel_or_reschedule"
            }
        
        return {
            "alert": False,
            "message": f"✅ 天气良好，预订正常",
            "booking_id": booking_id
        }
    
    def analyze_history(self, user_email: str) -> Dict:
        """
        📊 历史分析
        
        分析用户历史预订数据
        """
        bookings = self.booking.list_user_bookings(user_email)
        
        if not bookings:
            return {"message": "暂无历史数据"}
        
        # 统计
        court_frequency = {}
        time_frequency = {}
        total_spent = 0
        
        for b in bookings:
            court_frequency[b.court_name] = court_frequency.get(b.court_name, 0) + 1
            hour = int(b.start_time.split(":")[0])
            time_period = "morning" if hour < 12 else "afternoon" if hour < 18 else "evening"
            time_frequency[time_period] = time_frequency.get(time_period, 0) + 1
            total_spent += b.total_price
        
        # 找出最常去的球场
        favorite_court = max(court_frequency.items(), key=lambda x: x[1])
        
        # 最佳打球时间
        best_time = max(time_frequency.items(), key=lambda x: x[1])
        
        return {
            "total_bookings": len(bookings),
            "total_spent": round(total_spent, 2),
            "favorite_court": {
                "name": favorite_court[0],
                "visits": favorite_court[1]
            },
            "best_time_period": best_time[0],
            "time_distribution": time_frequency,
            "court_visits": court_frequency
        }


# 便捷接口
def search(postcode: str, radius: float = 5.0) -> List[Dict]:
    """便捷函数：搜索球场"""
    agent = TennisAgent()
    return agent.search_courts(postcode, radius)


def recommend(postcode: str, date: str) -> List[Dict]:
    """便捷函数：获取推荐"""
    agent = TennisAgent()
    return agent.get_recommendations(postcode, date)


def book(postcode: str, date: str, email: str) -> Dict:
    """便捷函数：一键搜索并预订"""
    agent = TennisAgent()
    result = agent.find_and_book(postcode, date, email)
    
    if "error" not in result:
        # 自动预订最佳推荐
        return agent.confirm_and_book(result["suggested_booking"], email)
    
    return result


if __name__ == "__main__":
    # 演示完整工作流
    print("="*60)
    print("🎾 Tennis Agent - 演示")
    print("="*60)
    
    agent = TennisAgent(mock_booking=True)
    
    # 测试完整工作流
    result = agent.find_and_book(
        postcode="SW19 7HX",
        date_str="2026-03-20",
        user_email="player@example.com",
        radius_km=10
    )
    
    if "error" not in result:
        # 确认预订
        final = agent.confirm_and_book(result["suggested_booking"], "player@example.com")
        
        print("\n" + "="*60)
        print("预订确认")
        print("="*60)
        print(final["confirmation"])
    
    # 测试历史分析
    print("\n" + "="*60)
    print("历史分析")
    print("="*60)
    analysis = agent.analyze_history("player@example.com")
    print(json.dumps(analysis, indent=2, ensure_ascii=False))

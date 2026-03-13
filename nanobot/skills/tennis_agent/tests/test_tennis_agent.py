"""Tennis Agent 测试套件"""

import pytest
from datetime import datetime, timedelta

from nanobot.skills.tennis_agent.court_finder import CourtFinder, find_courts
from nanobot.skills.tennis_agent.weather import WeatherChecker, check_weather
from nanobot.skills.tennis_agent.calendar import CalendarCoordinator, get_team_info
from nanobot.skills.tennis_agent.recommender import TennisRecommender, recommend
from nanobot.skills.tennis_agent.booking import BookingSystem, book_court
from nanobot.skills.tennis_agent.agent import TennisAgent


class TestCourtFinder:
    """球场搜索测试"""
    
    def test_init(self):
        finder = CourtFinder()
        assert len(finder.courts) > 0
    
    def test_search_by_postcode(self):
        finder = CourtFinder()
        results = finder.search_by_postcode("SW19 7HX", 10)
        assert len(results) > 0
        # 检查 Wimbledon Park 是否存在
        wimbledon = [c for c in results if c.id == "wimbledon-park"]
        assert len(wimbledon) > 0
    
    def test_distance_calculation(self):
        finder = CourtFinder()
        # 测试距离计算
        distance = finder._calculate_distance(51.5074, -0.1278, 51.4333, -0.2000)
        assert 5 < distance < 15  # 应该在 5-15km 之间
    
    def test_search_by_criteria(self):
        finder = CourtFinder()
        results = finder.search_by_criteria(
            postcode="SW19 7HX",
            radius_km=10,
            indoor_only=False,
            max_price=30.0
        )
        assert len(results) > 0
        # 检查价格过滤
        for court in results:
            assert court.price_per_hour <= 30.0
    
    def test_convenience_function(self):
        courts = find_courts("SW19 7HX", 5)
        assert isinstance(courts, list)
        if courts:
            assert "name" in courts[0]


class TestWeatherChecker:
    """天气检查测试"""
    
    def test_init(self):
        checker = WeatherChecker()
        assert checker.lat == 51.5074
        assert checker.lon == -0.1278
    
    def test_get_forecast(self):
        checker = WeatherChecker()
        forecasts = checker.get_forecast(days=3)
        assert isinstance(forecasts, list)
        if forecasts:
            assert hasattr(forecasts[0], 'temperature_c')
            assert hasattr(forecasts[0], 'is_rainy')
    
    def test_check_playable_hours(self):
        checker = WeatherChecker()
        tomorrow = datetime.now() + timedelta(days=1)
        slots = checker.check_playable_hours(tomorrow, duration_hours=2)
        assert isinstance(slots, list)
        if slots:
            assert "start_time" in slots[0]
            assert "playable" in slots[0]
    
    def test_weather_summary(self):
        checker = WeatherChecker()
        tomorrow = datetime.now() + timedelta(days=1)
        summary = checker.get_weather_summary(tomorrow)
        assert "date" in summary
        assert "will_rain" in summary
        assert "recommendation" in summary


class TestCalendarCoordinator:
    """日历协调测试"""
    
    def test_init(self):
        coord = CalendarCoordinator()
        assert len(coord.team_members) == 0
    
    def test_load_default_team(self):
        coord = CalendarCoordinator()
        coord.load_default_team()
        assert len(coord.team_members) > 0
    
    def test_find_common_slots(self):
        coord = CalendarCoordinator()
        coord.load_default_team()
        tomorrow = datetime.now() + timedelta(days=1)
        slots = coord.find_common_slots(tomorrow, duration_hours=2)
        assert isinstance(slots, list)
        if slots:
            assert hasattr(slots[0], 'available_members')
            assert hasattr(slots[0], 'member_count')
    
    def test_team_summary(self):
        coord = CalendarCoordinator()
        summary = coord.get_team_summary()
        assert "total_members" in summary


class TestRecommender:
    """推荐引擎测试"""
    
    def test_init(self):
        recommender = TennisRecommender()
        assert recommender.court_finder is not None
        assert recommender.weather is not None
    
    def test_generate_recommendations(self):
        recommender = TennisRecommender()
        tomorrow = datetime.now() + timedelta(days=1)
        recommendations = recommender.generate_recommendations(
            postcode="SW19 7HX",
            date=tomorrow,
            top_n=3
        )
        assert isinstance(recommendations, list)
        assert len(recommendations) <= 3
        if recommendations:
            assert recommendations[0].rank == 1
            assert hasattr(recommendations[0], 'score')
            assert hasattr(recommendations[0], 'reasoning')


class TestBookingSystem:
    """预订系统测试"""
    
    def test_create_booking(self):
        system = BookingSystem(mock_mode=True)
        booking = system.create_booking(
            court_id="test-court",
            court_name="Test Court",
            user_email="test@example.com",
            date="2026-03-20",
            start_time="14:00",
            duration_hours=2,
            price_per_hour=12.0,
            players=["Player1", "Player2"]
        )
        assert booking.id is not None
        assert booking.court_id == "test-court"
        assert booking.total_price == 24.0
    
    def test_get_booking(self):
        system = BookingSystem(mock_mode=True)
        booking = system.create_booking(
            court_id="test-court",
            court_name="Test Court",
            user_email="test@example.com",
            date="2026-03-20",
            start_time="14:00",
            duration_hours=2,
            price_per_hour=12.0,
            players=["Player1"]
        )
        retrieved = system.get_booking(booking.id)
        assert retrieved is not None
        assert retrieved.id == booking.id
    
    def test_cancel_booking(self):
        system = BookingSystem(mock_mode=True)
        booking = system.create_booking(
            court_id="test-court",
            court_name="Test Court",
            user_email="test@example.com",
            date="2026-03-20",
            start_time="14:00",
            duration_hours=2,
            price_per_hour=12.0,
            players=["Player1"]
        )
        assert system.cancel_booking(booking.id) is True
        cancelled = system.get_booking(booking.id)
        assert cancelled.status.value == "cancelled"


class TestTennisAgent:
    """Tennis Agent 集成测试"""
    
    def test_init(self):
        agent = TennisAgent(mock_booking=True)
        assert agent.court_finder is not None
        assert agent.weather is not None
        assert agent.calendar is not None
    
    def test_search_courts(self):
        agent = TennisAgent(mock_booking=True)
        courts = agent.search_courts("SW19 7HX", 5)
        assert isinstance(courts, list)
        if courts:
            assert "name" in courts[0]
            assert "price_per_hour" in courts[0]
    
    def test_check_weather(self):
        agent = TennisAgent(mock_booking=True)
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        weather = agent.check_weather(tomorrow)
        assert "summary" in weather
    
    def test_check_team_availability(self):
        agent = TennisAgent(mock_booking=True)
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        slots = agent.check_team_availability(tomorrow)
        assert isinstance(slots, list)
    
    def test_get_recommendations(self):
        agent = TennisAgent(mock_booking=True)
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        recommendations = agent.get_recommendations("SW19 7HX", tomorrow)
        assert isinstance(recommendations, list)
        assert len(recommendations) <= 3
    
    def test_full_workflow(self):
        agent = TennisAgent(mock_booking=True)
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        # 测试完整工作流
        result = agent.find_and_book(
            postcode="SW19 7HX",
            date_str=tomorrow,
            user_email="test@example.com"
        )
        
        assert "recommendations" in result
        assert "suggested_booking" in result
    
    def test_analyze_history(self):
        agent = TennisAgent(mock_booking=True)
        # 先创建一些预订
        agent.book(
            court_id="wimbledon-park",
            court_name="Wimbledon Park",
            user_email="history@example.com",
            date_str="2026-03-20",
            start_time="14:00",
            duration_hours=2,
            price_per_hour=12.0,
            players=["Player1", "Player2"]
        )
        
        analysis = agent.analyze_history("history@example.com")
        assert "total_bookings" in analysis
        assert analysis["total_bookings"] >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

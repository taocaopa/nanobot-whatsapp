"""天气检查模块 - Weather Checker

集成 Open-Meteo API（免费，无需 key）检查天气情况。
自动过滤雨天/恶劣天气时段。
"""

import requests
from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime, timedelta


@dataclass
class WeatherForecast:
    """天气预报数据类"""
    datetime: datetime
    temperature_c: float
    precipitation_mm: float
    precipitation_probability: int
    weather_code: int
    wind_speed_kmh: float
    is_day: bool
    
    @property
    def is_rainy(self) -> bool:
        """是否下雨"""
        return self.precipitation_mm > 0.1 or self.precipitation_probability > 50
    
    @property
    def is_heavy_rain(self) -> bool:
        """是否大雨"""
        return self.precipitation_mm > 2.5 or self.precipitation_probability > 80
    
    @property
    def is_playable(self) -> bool:
        """是否适合打网球"""
        # 不下雨且风速不太大
        return not self.is_rainy and self.wind_speed_kmh < 30
    
    @property
    def weather_description(self) -> str:
        """天气描述"""
        weather_codes = {
            0: "晴朗",
            1: "大部晴朗",
            2: "多云",
            3: "阴天",
            45: "雾",
            48: "雾凇",
            51: "毛毛雨",
            53: "中度毛毛雨",
            55: "大毛毛雨",
            61: "小雨",
            63: "中雨",
            65: "大雨",
            71: "小雪",
            73: "中雪",
            75: "大雪",
            80: "阵雨",
            81: "中度阵雨",
            82: "强阵雨",
            95: "雷雨",
            96: "雷伴有冰雹",
            99: "强雷伴有冰雹",
        }
        return weather_codes.get(self.weather_code, "未知")
    
    def to_dict(self) -> Dict:
        return {
            "datetime": self.datetime.isoformat(),
            "temperature_c": self.temperature_c,
            "precipitation_mm": self.precipitation_mm,
            "precipitation_probability": self.precipitation_probability,
            "weather_code": self.weather_code,
            "weather_description": self.weather_description,
            "wind_speed_kmh": self.wind_speed_kmh,
            "is_day": self.is_day,
            "is_rainy": self.is_rainy,
            "is_heavy_rain": self.is_heavy_rain,
            "is_playable": self.is_playable
        }


class WeatherChecker:
    """天气检查器"""
    
    API_URL = "https://api.open-meteo.com/v1/forecast"
    
    # 伦敦主要球场坐标
    LONDON_COORDS = {
        "wimbledon": (51.4333, -0.2000),
        "regents": (51.5313, -0.1560),
        "hyde": (51.5080, -0.1657),
        "battersea": (51.4778, -0.1546),
        "holland": (51.5025, -0.2033),
        "queens": (51.4875, -0.2106),
        "islington": (51.5442, -0.1163),
        "canary": (51.5049, -0.0195),
    }
    
    def __init__(self, lat: float = 51.5074, lon: float = -0.1278):
        """
        初始化天气检查器
        
        Args:
            lat: 纬度（默认伦敦市中心）
            lon: 经度（默认伦敦市中心）
        """
        self.lat = lat
        self.lon = lon
    
    def set_location_by_court(self, court_id: str):
        """根据球场 ID 设置位置"""
        coords = self.LONDON_COORDS.get(court_id)
        if coords:
            self.lat, self.lon = coords
    
    def get_forecast(self, days: int = 7) -> List[WeatherForecast]:
        """
        获取天气预报
        
        Args:
            days: 预报天数（1-16）
            
        Returns:
            每小时天气预报列表
        """
        params = {
            "latitude": self.lat,
            "longitude": self.lon,
            "hourly": [
                "temperature_2m",
                "precipitation",
                "precipitation_probability",
                "weather_code",
                "wind_speed_10m",
                "is_day"
            ],
            "timezone": "Europe/London",
            "forecast_days": days
        }
        
        try:
            response = requests.get(self.API_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            hourly = data.get("hourly", {})
            times = hourly.get("time", [])
            temps = hourly.get("temperature_2m", [])
            precip = hourly.get("precipitation", [])
            precip_prob = hourly.get("precipitation_probability", [])
            weather_codes = hourly.get("weather_code", [])
            wind = hourly.get("wind_speed_10m", [])
            is_day = hourly.get("is_day", [])
            
            forecasts = []
            for i in range(len(times)):
                forecast = WeatherForecast(
                    datetime=datetime.fromisoformat(times[i]),
                    temperature_c=temps[i],
                    precipitation_mm=precip[i],
                    precipitation_probability=precip_prob[i] if i < len(precip_prob) else 0,
                    weather_code=weather_codes[i],
                    wind_speed_kmh=wind[i],
                    is_day=bool(is_day[i]) if i < len(is_day) else True
                )
                forecasts.append(forecast)
            
            return forecasts
            
        except Exception as e:
            print(f"获取天气失败: {e}")
            return []
    
    def check_playable_hours(self, date: datetime, 
                            start_hour: int = 8,
                            end_hour: int = 22,
                            duration_hours: int = 2) -> List[Dict]:
        """
        检查指定日期适合打球的时间段
        
        Args:
            date: 日期
            start_hour: 最早开始时间
            end_hour: 最晚结束时间
            duration_hours: 打球时长
            
        Returns:
            可打球时段列表
        """
        forecasts = self.get_forecast(days=7)
        
        # 筛选指定日期的预报
        date_forecasts = [
            f for f in forecasts 
            if f.datetime.date() == date.date()
            and start_hour <= f.datetime.hour <= end_hour
        ]
        
        if not date_forecasts:
            return []
        
        # 检查每个可能的开始时间
        playable_slots = []
        for i in range(len(date_forecasts) - duration_hours + 1):
            slot_forecasts = date_forecasts[i:i + duration_hours]
            start_time = slot_forecasts[0].datetime
            end_time = slot_forecasts[-1].datetime + timedelta(hours=1)
            
            # 检查整个时段是否都适合打球
            all_playable = all(f.is_playable for f in slot_forecasts)
            any_rain = any(f.is_rainy for f in slot_forecasts)
            
            if all_playable and not any_rain:
                avg_temp = sum(f.temperature_c for f in slot_forecasts) / len(slot_forecasts)
                max_wind = max(f.wind_speed_kmh for f in slot_forecasts)
                
                playable_slots.append({
                    "start_time": start_time.isoformat(),
                    "end_time": end_time.isoformat(),
                    "duration_hours": duration_hours,
                    "average_temperature": round(avg_temp, 1),
                    "max_wind_speed": round(max_wind, 1),
                    "weather_description": slot_forecasts[0].weather_description,
                    "playable": True
                })
        
        return playable_slots
    
    def filter_courts_by_weather(self, courts: List[Dict], 
                                  date: datetime,
                                  duration_hours: int = 2) -> List[Dict]:
        """
        根据天气过滤球场
        
        优先推荐室内球场（天气不好时）或天气好的室外球场
        """
        playable_hours = self.check_playable_hours(date, duration_hours=duration_hours)
        weather_good = len(playable_hours) >= 3  # 至少有3个可打时段
        
        for court in courts:
            if court.get("indoor"):
                # 室内球场，天气不好时优先级更高
                court["weather_suitable"] = True
                court["weather_note"] = "室内球场，不受天气影响"
            else:
                # 室外球场，需要天气好
                court["weather_suitable"] = weather_good
                court["weather_note"] = "天气良好" if weather_good else "可能有雨，不推荐"
        
        return courts
    
    def get_weather_summary(self, date: datetime) -> Dict:
        """获取指定日期的天气摘要"""
        forecasts = self.get_forecast(days=7)
        date_forecasts = [f for f in forecasts if f.datetime.date() == date.date()]
        
        if not date_forecasts:
            return {"error": "无法获取天气数据"}
        
        daytime_forecasts = [f for f in date_forecasts if f.is_day]
        
        return {
            "date": date.date().isoformat(),
            "temperature_min": min(f.temperature_c for f in date_forecasts),
            "temperature_max": max(f.temperature_c for f in date_forecasts),
            "precipitation_total": sum(f.precipitation_mm for f in date_forecasts),
            "will_rain": any(f.is_rainy for f in date_forecasts),
            "will_heavy_rain": any(f.is_heavy_rain for f in date_forecasts),
            "daytime_hours": len(daytime_forecasts),
            "playable_hours": len([f for f in date_forecasts if f.is_playable]),
            "recommendation": "适合打球" if all(f.is_playable for f in daytime_forecasts[:8]) else "天气不佳"
        }


# 便捷函数
def check_weather(lat: float = 51.5074, lon: float = -0.1278, days: int = 3) -> List[Dict]:
    """便捷函数：获取天气预报"""
    checker = WeatherChecker(lat, lon)
    forecasts = checker.get_forecast(days)
    return [f.to_dict() for f in forecasts]


def get_playable_slots(date_str: str, lat: float = 51.5074, lon: float = -0.1278) -> List[Dict]:
    """便捷函数：获取可打球时段"""
    date = datetime.fromisoformat(date_str)
    checker = WeatherChecker(lat, lon)
    return checker.check_playable_hours(date)


if __name__ == "__main__":
    # 测试
    checker = WeatherChecker()
    tomorrow = datetime.now() + timedelta(days=1)
    
    print("=== 天气摘要 ===")
    summary = checker.get_weather_summary(tomorrow)
    print(f"日期: {summary['date']}")
    print(f"温度: {summary['temperature_min']}°C - {summary['temperature_max']}°C")
    print(f"会下雨吗: {'是' if summary['will_rain'] else '否'}")
    print(f"推荐: {summary['recommendation']}")
    
    print("\n=== 可打球时段 ===")
    slots = checker.check_playable_hours(tomorrow)
    for slot in slots[:5]:
        print(f"- {slot['start_time']} ({slot['duration_hours']}小时) {slot['weather_description']}")

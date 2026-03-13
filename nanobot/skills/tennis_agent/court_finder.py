"""球场搜索模块 - Court Finder

支持搜索伦敦地区的网球场，集成多个数据源。
"""

import json
import requests
from dataclasses import dataclass
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import re


@dataclass
class TennisCourt:
    """网球场数据类"""
    id: str
    name: str
    address: str
    postcode: str
    lat: float
    lon: float
    courts_count: int
    surface: str  # hard, grass, clay, carpet
    indoor: bool
    price_per_hour: float
    rating: float
    facilities: List[str]  # lights, parking, changing_rooms, etc.
    available_slots: List[Dict] = None
    distance_km: float = 0.0
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "address": self.address,
            "postcode": self.postcode,
            "lat": self.lat,
            "lon": self.lon,
            "courts_count": self.courts_count,
            "surface": self.surface,
            "indoor": self.indoor,
            "price_per_hour": self.price_per_hour,
            "rating": self.rating,
            "facilities": self.facilities,
            "available_slots": self.available_slots or [],
            "distance_km": round(self.distance_km, 2)
        }


class CourtFinder:
    """球场搜索器"""
    
    # 伦敦主要网球场数据源
    LONDON_COURTS_DB = [
        {
            "id": "wimbledon-park",
            "name": "Wimbledon Park Tennis Courts",
            "address": "Wimbledon Park, Homefield Rd, London",
            "postcode": "SW19 7HX",
            "lat": 51.4333,
            "lon": -0.2000,
            "courts_count": 20,
            "surface": "hard",
            "indoor": False,
            "price_per_hour": 12.0,
            "rating": 4.7,
            "facilities": ["lights", "parking", "changing_rooms", "cafe"]
        },
        {
            "id": "regents-park",
            "name": "Regent's Park Tennis Centre",
            "address": "Inner Circle, Regent's Park, London",
            "postcode": "NW1 4NR",
            "lat": 51.5313,
            "lon": -0.1560,
            "courts_count": 12,
            "surface": "hard",
            "indoor": True,
            "price_per_hour": 15.0,
            "rating": 4.5,
            "facilities": ["lights", "parking", "changing_rooms", "coaching"]
        },
        {
            "id": "hyde-park",
            "name": "Hyde Park Tennis Centre",
            "address": "Hyde Park, London",
            "postcode": "W2 2UH",
            "lat": 51.5080,
            "lon": -0.1657,
            "courts_count": 8,
            "surface": "hard",
            "indoor": False,
            "price_per_hour": 10.0,
            "rating": 4.3,
            "facilities": ["lights", "changing_rooms"]
        },
        {
            "id": "battersea-park",
            "name": "Battersea Park Tennis Courts",
            "address": "Battersea Park, London",
            "postcode": "SW11 4NJ",
            "lat": 51.4778,
            "lon": -0.1546,
            "courts_count": 10,
            "surface": "hard",
            "indoor": False,
            "price_per_hour": 11.0,
            "rating": 4.4,
            "facilities": ["lights", "parking", "cafe"]
        },
        {
            "id": "holland-park",
            "name": "Holland Park Tennis Courts",
            "address": "Ilchester Place, London",
            "postcode": "W8 6LU",
            "lat": 51.5025,
            "lon": -0.2033,
            "courts_count": 6,
            "surface": "clay",
            "indoor": False,
            "price_per_hour": 14.0,
            "rating": 4.6,
            "facilities": ["lights", "changing_rooms"]
        },
        {
            "id": "queens-club",
            "name": "Queen's Club",
            "address": "Palliser Rd, London",
            "postcode": "W14 9EQ",
            "lat": 51.4875,
            "lon": -0.2106,
            "courts_count": 28,
            "surface": "grass",
            "indoor": True,
            "price_per_hour": 35.0,
            "rating": 4.9,
            "facilities": ["lights", "parking", "changing_rooms", "cafe", "coaching", "pro_shop"]
        },
        {
            "id": "islington-tennis",
            "name": "Islington Tennis Centre",
            "address": "Market Rd, London",
            "postcode": "N7 9PL",
            "lat": 51.5442,
            "lon": -0.1163,
            "courts_count": 6,
            "surface": "hard",
            "indoor": True,
            "price_per_hour": 16.0,
            "rating": 4.2,
            "facilities": ["lights", "parking", "changing_rooms", "coaching"]
        },
        {
            "id": "canary-wharf",
            "name": "Canary Wharf Tennis",
            "address": "Cabot Place Shopping Centre, London",
            "postcode": "E14 4QT",
            "lat": 51.5049,
            "lon": -0.0195,
            "courts_count": 4,
            "surface": "carpet",
            "indoor": True,
            "price_per_hour": 25.0,
            "rating": 4.4,
            "facilities": ["lights", "changing_rooms"]
        }
    ]
    
    def __init__(self):
        self.courts = [TennisCourt(**court) for court in self.LONDON_COURTS_DB]
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """计算两点间距离（公里）- 使用 Haversine 公式"""
        import math
        R = 6371  # 地球半径（公里）
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = (math.sin(delta_lat / 2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
    
    def _postcode_to_coords(self, postcode: str) -> Optional[tuple]:
        """将邮编转换为坐标（简化版，实际应使用 API）"""
        # 伦敦主要区域邮编坐标映射
        postcode_coords = {
            "SW": (51.45, -0.15),
            "W": (51.50, -0.18),
            "NW": (51.53, -0.16),
            "N": (51.55, -0.12),
            "E": (51.52, -0.05),
            "SE": (51.48, -0.05),
            "EC": (51.52, -0.08),
            "WC": (51.52, -0.12),
        }
        
        postcode_prefix = postcode[:2].upper()
        return postcode_coords.get(postcode_prefix)
    
    def search_by_postcode(self, postcode: str, radius_km: float = 5.0) -> List[TennisCourt]:
        """
        根据邮编和半径搜索球场
        
        Args:
            postcode: 邮编（如 SW19 7HX）
            radius_km: 搜索半径（公里）
            
        Returns:
            符合条件的球场列表（按距离排序）
        """
        user_coords = self._postcode_to_coords(postcode)
        if not user_coords:
            return []
        
        user_lat, user_lon = user_coords
        
        # 计算距离并过滤
        results = []
        for court in self.courts:
            distance = self._calculate_distance(
                user_lat, user_lon, court.lat, court.lon
            )
            if distance <= radius_km:
                court.distance_km = distance
                results.append(court)
        
        # 按距离排序
        results.sort(key=lambda x: x.distance_km)
        return results
    
    def search_by_criteria(self, 
                          postcode: str,
                          radius_km: float = 5.0,
                          indoor_only: bool = False,
                          max_price: Optional[float] = None,
                          surface_type: Optional[str] = None,
                          min_rating: float = 0.0) -> List[TennisCourt]:
        """
        根据多个条件搜索球场
        
        Args:
            postcode: 邮编
            radius_km: 搜索半径
            indoor_only: 仅室内球场
            max_price: 最高价格/小时
            surface_type: 场地类型 (hard, grass, clay, carpet)
            min_rating: 最低评分
        """
        results = self.search_by_postcode(postcode, radius_km)
        
        # 应用过滤条件
        filtered = []
        for court in results:
            if indoor_only and not court.indoor:
                continue
            if max_price and court.price_per_hour > max_price:
                continue
            if surface_type and court.surface != surface_type:
                continue
            if court.rating < min_rating:
                continue
            filtered.append(court)
        
        return filtered
    
    def get_court_by_id(self, court_id: str) -> Optional[TennisCourt]:
        """根据 ID 获取球场信息"""
        for court in self.courts:
            if court.id == court_id:
                return court
        return None
    
    def generate_mock_availability(self, court: TennisCourt, 
                                   date: datetime,
                                   duration_hours: int = 2) -> List[Dict]:
        """生成模拟的可用时段（实际应用应调用真实 API）"""
        slots = []
        start_hour = 8  # 8 AM
        end_hour = 22   # 10 PM
        
        for hour in range(start_hour, end_hour - duration_hours + 1):
            slot_time = date.replace(hour=hour, minute=0, second=0)
            
            # 模拟可用性（70% 概率可用）
            import random
            is_available = random.random() < 0.7
            
            if is_available:
                slots.append({
                    "start_time": slot_time.isoformat(),
                    "end_time": (slot_time + timedelta(hours=duration_hours)).isoformat(),
                    "duration_hours": duration_hours,
                    "available": True,
                    "price_total": court.price_per_hour * duration_hours
                })
        
        return slots


# 便捷函数
def find_courts(postcode: str, radius_km: float = 5.0) -> List[Dict]:
    """便捷函数：搜索球场并返回字典列表"""
    finder = CourtFinder()
    courts = finder.search_by_postcode(postcode, radius_km)
    return [court.to_dict() for court in courts]


if __name__ == "__main__":
    # 测试
    finder = CourtFinder()
    results = finder.search_by_postcode("SW19 7HX", 10)
    print(f"找到 {len(results)} 个球场")
    for court in results:
        print(f"- {court.name} ({court.distance_km:.1f}km): £{court.price_per_hour}/小时")

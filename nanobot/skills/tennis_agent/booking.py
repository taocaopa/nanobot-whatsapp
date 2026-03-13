"""预订模块 - Booking System

完成球场预订流程，支持模拟预订和真实 API 集成。
"""

import json
import uuid
from dataclasses import dataclass
from typing import Dict, Optional, List
from datetime import datetime
from enum import Enum


class BookingStatus(Enum):
    """预订状态"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


@dataclass
class Booking:
    """预订信息"""
    id: str
    court_id: str
    court_name: str
    user_email: str
    date: str
    start_time: str
    end_time: str
    duration_hours: int
    players: List[str]
    total_price: float
    status: BookingStatus
    created_at: str
    notes: str = ""
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "court_id": self.court_id,
            "court_name": self.court_name,
            "user_email": self.user_email,
            "date": self.date,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_hours": self.duration_hours,
            "players": self.players,
            "total_price": self.total_price,
            "status": self.status.value,
            "created_at": self.created_at,
            "notes": self.notes
        }


class BookingSystem:
    """预订系统"""
    
    def __init__(self, mock_mode: bool = True):
        """
        初始化预订系统
        
        Args:
            mock_mode: True 为模拟模式（演示用），False 为真实预订
        """
        self.mock_mode = mock_mode
        self.bookings: Dict[str, Booking] = {}
        self.booking_file = "/tmp/tennis_bookings.json"
        self._load_bookings()
    
    def _load_bookings(self):
        """从文件加载预订记录"""
        try:
            with open(self.booking_file, 'r') as f:
                data = json.load(f)
                self.bookings = {
                    k: Booking(
                        id=v['id'],
                        court_id=v['court_id'],
                        court_name=v['court_name'],
                        user_email=v['user_email'],
                        date=v['date'],
                        start_time=v['start_time'],
                        end_time=v['end_time'],
                        duration_hours=v['duration_hours'],
                        players=v['players'],
                        total_price=v['total_price'],
                        status=BookingStatus(v['status']),
                        created_at=v['created_at'],
                        notes=v.get('notes', '')
                    )
                    for k, v in data.items()
                }
        except FileNotFoundError:
            self.bookings = {}
    
    def _save_bookings(self):
        """保存预订记录到文件"""
        data = {k: v.to_dict() for k, v in self.bookings.items()}
        with open(self.booking_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def create_booking(self,
                      court_id: str,
                      court_name: str,
                      user_email: str,
                      date: str,
                      start_time: str,
                      duration_hours: int,
                      price_per_hour: float,
                      players: List[str],
                      notes: str = "") -> Booking:
        """
        创建预订
        
        Args:
            court_id: 球场 ID
            court_name: 球场名称
            user_email: 预订人邮箱
            date: 日期 (YYYY-MM-DD)
            start_time: 开始时间 (HH:MM)
            duration_hours: 时长（小时）
            price_per_hour: 每小时价格
            players: 参与球员列表
            notes: 备注
            
        Returns:
            Booking 对象
        """
        # 计算结束时间
        from datetime import datetime, timedelta
        start_dt = datetime.strptime(f"{date} {start_time}", "%Y-%m-%d %H:%M")
        end_dt = start_dt + timedelta(hours=duration_hours)
        end_time = end_dt.strftime("%H:%M")
        
        # 计算总价
        total_price = price_per_hour * duration_hours
        
        # 创建预订
        booking = Booking(
            id=str(uuid.uuid4())[:8],
            court_id=court_id,
            court_name=court_name,
            user_email=user_email,
            date=date,
            start_time=start_time,
            end_time=end_time,
            duration_hours=duration_hours,
            players=players,
            total_price=total_price,
            status=BookingStatus.CONFIRMED if self.mock_mode else BookingStatus.PENDING,
            created_at=datetime.now().isoformat(),
            notes=notes
        )
        
        # 保存预订
        self.bookings[booking.id] = booking
        self._save_bookings()
        
        # 如果是模拟模式，打印确认信息
        if self.mock_mode:
            print(f"✅ 模拟预订成功！")
            print(f"预订号: {booking.id}")
            print(f"球场: {court_name}")
            print(f"时间: {date} {start_time} - {end_time}")
            print(f"总价: £{total_price}")
        
        return booking
    
    def get_booking(self, booking_id: str) -> Optional[Booking]:
        """获取预订信息"""
        return self.bookings.get(booking_id)
    
    def cancel_booking(self, booking_id: str) -> bool:
        """取消预订"""
        booking = self.bookings.get(booking_id)
        if not booking:
            return False
        
        booking.status = BookingStatus.CANCELLED
        self._save_bookings()
        return True
    
    def list_user_bookings(self, user_email: str) -> List[Booking]:
        """列出用户的所有预订"""
        return [
            b for b in self.bookings.values()
            if b.user_email == user_email and b.status != BookingStatus.CANCELLED
        ]
    
    def list_all_bookings(self) -> List[Booking]:
        """列出所有预订"""
        return list(self.bookings.values())
    
    def check_availability(self, court_id: str, date: str, 
                          start_time: str, duration_hours: int) -> bool:
        """
        检查时段是否可用
        
        检查是否有重叠预订
        """
        from datetime import datetime, timedelta
        
        new_start = datetime.strptime(f"{date} {start_time}", "%Y-%m-%d %H:%M")
        new_end = new_start + timedelta(hours=duration_hours)
        
        for booking in self.bookings.values():
            if (booking.court_id == court_id and 
                booking.date == date and 
                booking.status == BookingStatus.CONFIRMED):
                
                book_start = datetime.strptime(
                    f"{booking.date} {booking.start_time}", "%Y-%m-%d %H:%M"
                )
                book_end = datetime.strptime(
                    f"{booking.date} {booking.end_time}", "%Y-%m-%d %H:%M"
                )
                
                # 检查时间重叠
                if not (new_end <= book_start or new_start >= book_end):
                    return False
        
        return True
    
    def generate_booking_confirmation(self, booking_id: str) -> str:
        """生成预订确认文本"""
        booking = self.get_booking(booking_id)
        if not booking:
            return "预订未找到"
        
        text = f"🎾 预订确认\n"
        text += f"{'='*40}\n"
        text += f"预订号: {booking.id}\n"
        text += f"球场: {booking.court_name}\n"
        text += f"日期: {booking.date}\n"
        text += f"时间: {booking.start_time} - {booking.end_time}\n"
        text += f"时长: {booking.duration_hours} 小时\n"
        text += f"\n参与人员:\n"
        for i, player in enumerate(booking.players, 1):
            text += f"  {i}. {player}\n"
        text += f"\n总价: £{booking.total_price}\n"
        text += f"状态: {booking.status.value.upper()}\n"
        if booking.notes:
            text += f"\n备注: {booking.notes}\n"
        text += f"{'='*40}\n"
        text += f"预订时间: {booking.created_at}\n"
        
        return text
    
    def generate_calendar_invite(self, booking_id: str) -> Dict:
        """生成日历邀请数据"""
        booking = self.get_booking(booking_id)
        if not booking:
            return {}
        
        from datetime import datetime
        
        start_dt = datetime.strptime(
            f"{booking.date} {booking.start_time}", "%Y-%m-%d %H:%M"
        )
        end_dt = datetime.strptime(
            f"{booking.date} {booking.end_time}", "%Y-%m-%d %H:%M"
        )
        
        return {
            "title": f"🎾 网球 - {booking.court_name}",
            "location": booking.court_name,
            "start_time": start_dt.isoformat(),
            "end_time": end_dt.isoformat(),
            "description": f"网球活动\n预订号: {booking.id}\n参与人员: {', '.join(booking.players)}",
            "attendees": booking.players
        }


# 便捷函数
def book_court(court_id: str, court_name: str, user_email: str,
               date: str, start_time: str, duration: int,
               price: float, players: List[str]) -> Dict:
    """便捷函数：预订球场"""
    system = BookingSystem(mock_mode=True)
    booking = system.create_booking(
        court_id=court_id,
        court_name=court_name,
        user_email=user_email,
        date=date,
        start_time=start_time,
        duration_hours=duration,
        price_per_hour=price,
        players=players
    )
    return booking.to_dict()


def get_booking_details(booking_id: str) -> Dict:
    """便捷函数：获取预订详情"""
    system = BookingSystem()
    booking = system.get_booking(booking_id)
    return booking.to_dict() if booking else {}


if __name__ == "__main__":
    # 测试
    system = BookingSystem(mock_mode=True)
    
    print("=== 创建预订 ===")
    booking = system.create_booking(
        court_id="wimbledon-park",
        court_name="Wimbledon Park Tennis Courts",
        user_email="user@example.com",
        date="2026-03-20",
        start_time="14:00",
        duration_hours=2,
        price_per_hour=12.0,
        players=["张三", "李四", "王五"],
        notes="周末练习"
    )
    
    print("\n=== 预订确认 ===")
    print(system.generate_booking_confirmation(booking.id))
    
    print("\n=== 日历邀请 ===")
    invite = system.generate_calendar_invite(booking.id)
    print(json.dumps(invite, indent=2, ensure_ascii=False))

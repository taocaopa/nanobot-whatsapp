"""日历协调模块 - Calendar Coordinator

集成飞书日历/Google Calendar，查询队友忙闲时间。
"""

from dataclasses import dataclass
from typing import List, Dict, Optional, Set
from datetime import datetime, timedelta
import json


@dataclass
class TeamMember:
    """队友信息"""
    id: str
    name: str
    email: str
    skill_level: str  # beginner, intermediate, advanced, pro
    preferred_times: List[str]  # ["weekday_evening", "weekend_morning"]
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "skill_level": self.skill_level,
            "preferred_times": self.preferred_times
        }


@dataclass
class TimeSlot:
    """时间段"""
    start_time: datetime
    end_time: datetime
    available_members: List[str]
    unavailable_members: List[str]
    
    @property
    def member_count(self) -> int:
        return len(self.available_members)
    
    def to_dict(self) -> Dict:
        return {
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "duration_hours": (self.end_time - self.start_time).total_seconds() / 3600,
            "available_members": self.available_members,
            "unavailable_members": self.unavailable_members,
            "member_count": self.member_count
        }


class CalendarCoordinator:
    """日历协调器"""
    
    def __init__(self):
        self.team_members: List[TeamMember] = []
        self.mock_busy_slots: Dict[str, List[tuple]] = {}  # 模拟忙闲数据
    
    def add_team_member(self, member: TeamMember):
        """添加队友"""
        self.team_members.append(member)
    
    def load_default_team(self):
        """加载默认球队"""
        default_team = [
            TeamMember(
                id="user1",
                name="张三",
                email="zhangsan@example.com",
                skill_level="intermediate",
                preferred_times=["weekday_evening", "weekend_morning"]
            ),
            TeamMember(
                id="user2",
                name="李四",
                email="lisi@example.com",
                skill_level="advanced",
                preferred_times=["weekend_morning", "weekend_afternoon"]
            ),
            TeamMember(
                id="user3",
                name="王五",
                email="wangwu@example.com",
                skill_level="intermediate",
                preferred_times=["weekday_evening", "weekend_afternoon"]
            ),
            TeamMember(
                id="user4",
                name="赵六",
                email="zhaoliu@example.com",
                skill_level="beginner",
                preferred_times=["weekend_morning"]
            ),
        ]
        for member in default_team:
            self.add_team_member(member)
    
    def _generate_mock_busy_slots(self, member_id: str, date: datetime) -> List[tuple]:
        """生成模拟的忙闲数据（实际应用应调用日历 API）"""
        import random
        
        # 基于成员 ID 和日期生成一致的随机数据
        random.seed(f"{member_id}_{date.date()}")
        
        busy_slots = []
        # 随机生成 1-3 个忙时段
        num_busy = random.randint(1, 3)
        
        for _ in range(num_busy):
            start_hour = random.randint(9, 18)
            duration = random.choice([1, 2, 3])
            
            start = date.replace(hour=start_hour, minute=0)
            end = start + timedelta(hours=duration)
            busy_slots.append((start, end))
        
        return busy_slots
    
    def get_member_availability(self, member_id: str, 
                                 date: datetime,
                                 start_hour: int = 8,
                                 end_hour: int = 22) -> List[Dict]:
        """
        获取单个成员的可用时间
        
        Args:
            member_id: 成员 ID
            date: 日期
            start_hour: 最早时间
            end_hour: 最晚时间
            
        Returns:
            可用时段列表
        """
        # 获取忙时段（模拟）
        if member_id not in self.mock_busy_slots:
            self.mock_busy_slots[member_id] = self._generate_mock_busy_slots(member_id, date)
        
        busy_slots = self.mock_busy_slots[member_id]
        
        # 计算可用时段
        available_slots = []
        current_time = date.replace(hour=start_hour, minute=0)
        day_end = date.replace(hour=end_hour, minute=0)
        
        for busy_start, busy_end in sorted(busy_slots):
            if current_time < busy_start:
                available_slots.append({
                    "start": current_time,
                    "end": busy_start
                })
            current_time = max(current_time, busy_end)
        
        if current_time < day_end:
            available_slots.append({
                "start": current_time,
                "end": day_end
            })
        
        return available_slots
    
    def find_common_slots(self, 
                         date: datetime,
                         duration_hours: int = 2,
                         min_members: int = 2,
                         start_hour: int = 8,
                         end_hour: int = 22) -> List[TimeSlot]:
        """
        找出所有队友的共同可用时间
        
        Args:
            date: 日期
            duration_hours: 需要的连续时长
            min_members: 最少需要的成员数
            start_hour: 最早开始时间
            end_hour: 最晚结束时间
            
        Returns:
            共同可用时段列表
        """
        if not self.team_members:
            self.load_default_team()
        
        # 生成所有可能的时间段（以小时为单位）
        possible_slots = []
        for hour in range(start_hour, end_hour - duration_hours + 1):
            slot_start = date.replace(hour=hour, minute=0)
            slot_end = slot_start + timedelta(hours=duration_hours)
            possible_slots.append((slot_start, slot_end))
        
        # 检查每个时间段哪些成员有空
        common_slots = []
        for slot_start, slot_end in possible_slots:
            available = []
            unavailable = []
            
            for member in self.team_members:
                member_availability = self.get_member_availability(
                    member.id, date, start_hour, end_hour
                )
                
                # 检查成员在这个时段是否有空
                is_available = False
                for avail in member_availability:
                    avail_start = datetime.fromisoformat(avail["start"].isoformat()) if isinstance(avail["start"], datetime) else avail["start"]
                    avail_end = datetime.fromisoformat(avail["end"].isoformat()) if isinstance(avail["end"], datetime) else avail["end"]
                    
                    if avail_start <= slot_start and avail_end >= slot_end:
                        is_available = True
                        break
                
                if is_available:
                    available.append(member.name)
                else:
                    unavailable.append(member.name)
            
            if len(available) >= min_members:
                common_slots.append(TimeSlot(
                    start_time=slot_start,
                    end_time=slot_end,
                    available_members=available,
                    unavailable_members=unavailable
                ))
        
        # 按可用成员数量排序
        common_slots.sort(key=lambda x: x.member_count, reverse=True)
        return common_slots
    
    def get_team_summary(self) -> Dict:
        """获取球队摘要"""
        if not self.team_members:
            self.load_default_team()
        
        skill_levels = {}
        for member in self.team_members:
            level = member.skill_level
            skill_levels[level] = skill_levels.get(level, 0) + 1
        
        return {
            "total_members": len(self.team_members),
            "skill_distribution": skill_levels,
            "members": [m.to_dict() for m in self.team_members]
        }
    
    def suggest_optimal_time(self, 
                            date: datetime,
                            duration_hours: int = 2,
                            prefer_evening: bool = False) -> Optional[TimeSlot]:
        """
        建议最佳时间
        
        考虑因素：
        1. 可用成员最多
        2. 成员偏好时间（周末早上、工作日晚间）
        3. 偏好时间段（如有）
        """
        slots = self.find_common_slots(date, duration_hours)
        
        if not slots:
            return None
        
        # 评分
        def score_slot(slot: TimeSlot) -> float:
            score = slot.member_count * 10  # 基础分：成员数
            
            # 时间偏好加分
            hour = slot.start_time.hour
            is_weekend = slot.start_time.weekday() >= 5
            
            if is_weekend and 8 <= hour <= 12:
                score += 5  # 周末早上加分
            elif not is_weekend and 18 <= hour <= 21:
                score += 5  # 工作日晚间加分
            
            if prefer_evening and hour >= 18:
                score += 3
            
            return score
        
        # 返回评分最高的
        return max(slots, key=score_slot)


# 便捷函数
def find_common_time(team_members: List[str], 
                     date_str: str, 
                     duration_hours: int = 2) -> List[Dict]:
    """便捷函数：找共同时间"""
    date = datetime.fromisoformat(date_str)
    coordinator = CalendarCoordinator()
    coordinator.load_default_team()
    
    slots = coordinator.find_common_slots(date, duration_hours)
    return [slot.to_dict() for slot in slots[:5]]


def get_team_info() -> Dict:
    """便捷函数：获取球队信息"""
    coordinator = CalendarCoordinator()
    return coordinator.get_team_summary()


if __name__ == "__main__":
    # 测试
    coordinator = CalendarCoordinator()
    coordinator.load_default_team()
    
    print("=== 球队信息 ===")
    summary = coordinator.get_team_summary()
    print(f"成员数: {summary['total_members']}")
    print(f"水平分布: {summary['skill_distribution']}")
    
    tomorrow = datetime.now() + timedelta(days=1)
    print(f"\n=== {tomorrow.date()} 的共同时间 ===")
    
    slots = coordinator.find_common_slots(tomorrow, duration_hours=2)
    for slot in slots[:3]:
        print(f"\n{slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}")
        print(f"  可参加: {', '.join(slot.available_members)} ({slot.member_count}人)")
        print(f"  不可参加: {', '.join(slot.unavailable_members)}")
    
    optimal = coordinator.suggest_optimal_time(tomorrow)
    if optimal:
        print(f"\n推荐时间: {optimal.start_time.strftime('%H:%M')} - {optimal.end_time.strftime('%H:%M')}")

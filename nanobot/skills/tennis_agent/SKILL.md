---
name: tennis-agent
description: 🎾 Tennis Agent — 你的 AI 球场管家。自动搜索球场、检查天气、协调队友时间、智能推荐、一键预订。
version: 1.0.0
author: taocaopa
---

# 🎾 Tennis Agent — 你的 AI 球场管家

> 专为伦敦网球爱好者设计的 AI Agent，解决订场难题

## ✨ 为什么这个项目能赢？

1. **真实痛点**：伦敦网球场地紧俏，订场流程繁琐
2. **Agentic 价值**：多工具协调（天气+地图+日历+预订）是 agent 的典型场景
3. **可演示性**：现场可以完整演示一个端到端的工作流
4. **技术深度**：涉及 API 集成、决策逻辑、自动化执行

---

## 🎯 核心功能 (P0)

| 功能 | 描述 | 状态 |
|------|------|------|
| 🎾 **球场搜索** | 输入邮编+半径，返回可用球场列表 | ✅ 完成 |
| 🌤️ **天气检查** | 自动过滤雨天/恶劣天气时段 | ✅ 完成 |
| 👥 **队友协调** | 查询队友日历忙闲，找出共同可用时间 | ✅ 完成 |
| 📅 **智能推荐** | 综合天气+球场+队友时间，推荐最佳3个选项 | ✅ 完成 |
| ✅ **一键预订** | 选好后 agent 自动完成预订流程 | ✅ 完成 |

---

## 🚀 快速开始

### 1. 安装

```bash
cd /workspace/projects/nanobot-whatsapp
pip install -e .
```

### 2. 使用 Tennis Agent

```python
from nanobot.skills.tennis_agent.agent import TennisAgent

# 初始化
agent = TennisAgent()

# 搜索球场
courts = agent.search_courts("SW19 7HX", radius_km=5)

# 获取推荐
recommendations = agent.get_recommendations("SW19 7HX", "2026-03-20")

# 完整工作流
result = agent.find_and_book(
    postcode="SW19 7HX",
    date_str="2026-03-20",
    user_email="player@example.com"
)
```

### 3. CLI 使用

```bash
# 搜索球场
python -m nanobot.skills.tennis_agent.agent
```

---

## 📋 API 参考

### 🎾 球场搜索

```python
courts = agent.search_courts(
    postcode="SW19 7HX",      # 邮编
    radius_km=5.0,            # 搜索半径
    indoor_only=False,        # 仅室内
    max_price=20.0,           # 最高价格
    surface_type="hard",      # 场地类型
    min_rating=4.0            # 最低评分
)
```

返回示例：
```json
{
  "id": "wimbledon-park",
  "name": "Wimbledon Park Tennis Courts",
  "address": "Wimbledon Park, Homefield Rd, London",
  "distance_km": 0.5,
  "price_per_hour": 12.0,
  "rating": 4.7,
  "indoor": false,
  "surface": "hard"
}
```

### 🌤️ 天气检查

```python
weather = agent.check_weather(
    date_str="2026-03-20",
    lat=51.4333,
    lon=-0.2000
)
```

返回示例：
```json
{
  "summary": {
    "date": "2026-03-20",
    "temperature_min": 8.5,
    "temperature_max": 15.2,
    "will_rain": false,
    "recommendation": "适合打球"
  },
  "playable_hours": [
    {"start_time": "08:00", "end_time": "10:00", "weather_description": "晴朗"}
  ]
}
```

### 👥 队友协调

```python
slots = agent.check_team_availability(
    date_str="2026-03-20",
    duration_hours=2
)
```

返回示例：
```json
{
  "start_time": "2026-03-20T14:00:00",
  "end_time": "2026-03-20T16:00:00",
  "available_members": ["张三", "李四", "王五"],
  "unavailable_members": ["赵六"],
  "member_count": 3
}
```

### 📅 智能推荐

```python
recommendations = agent.get_recommendations(
    postcode="SW19 7HX",
    date_str="2026-03-20",
    radius_km=5.0
)
```

返回示例：
```json
{
  "rank": 1,
  "score": 87.5,
  "court": { ... },
  "time_slot": { ... },
  "weather": { ... },
  "team_availability": { ... },
  "reasoning": "高评分球场 (4.7⭐)；距离近 (0.5km)；3人可参加；天气良好"
}
```

### ✅ 一键预订

```python
booking = agent.book(
    court_id="wimbledon-park",
    court_name="Wimbledon Park Tennis Courts",
    user_email="player@example.com",
    date_str="2026-03-20",
    start_time="14:00",
    duration_hours=2,
    price_per_hour=12.0,
    players=["张三", "李四", "王五"]
)
```

---

## 🔄 完整工作流

```python
# Step 1: 获取推荐
result = agent.find_and_book(
    postcode="SW19 7HX",
    date_str="2026-03-20",
    user_email="player@example.com"
)

# Step 2: 确认并预订
if "suggested_booking" in result:
    final = agent.confirm_and_book(
        result["suggested_booking"],
        "player@example.com"
    )
    print(final["confirmation"])
```

---

## 📊 P1 加分功能

| 功能 | 描述 | 状态 |
|------|------|------|
| 🎯 **Match Level** | 根据水平推荐场地 | ✅ 完成 |
| ⏰ **智能提醒** | 开场前2小时检查天气 | ✅ 完成 |
| 🔄 **自动取消** | 恶劣天气自动取消 | 🔄 待实现 |
| 📊 **历史分析** | 推荐最常去的球场 | ✅ 完成 |

---

## 🏗️ 项目结构

```
nanobot/skills/tennis_agent/
├── __init__.py           # 模块初始化
├── agent.py              # 🎯 主控制器
├── court_finder.py       # 🎾 球场搜索
├── weather.py            # 🌤️ 天气检查
├── calendar.py           # 👥 队友协调
├── recommender.py        # 📅 智能推荐
├── booking.py            # ✅ 预订系统
├── tests/                # 测试文件
│   ├── test_court_finder.py
│   ├── test_weather.py
│   ├── test_calendar.py
│   ├── test_recommender.py
│   ├── test_booking.py
│   └── test_agent.py
└── data/                 # 数据文件
    └── london_courts.json
```

---

## 🧪 测试

```bash
# 运行所有测试
pytest nanobot/skills/tennis_agent/tests/ -v

# 运行单个测试
pytest nanobot/skills/tennis_agent/tests/test_agent.py -v
```

---

## 🔧 集成到 NanoBot

### 1. 创建 Skill 配置

在 `~/.nanobot/config.json` 中添加：

```json
{
  "skills": {
    "tennis_agent": {
      "enabled": true,
      "default_location": "SW19 7HX",
      "mock_booking": true
    }
  }
}
```

### 2. 使用 WhatsApp 交互

用户可以通过 WhatsApp 发送：

```
帮我找下周六 SW19 附近的网球场
```

Agent 会回复：
```
🎾 找到 3 个推荐选项：

推荐 #1 (评分: 87.5)
🏟️ 球场: Wimbledon Park Tennis Courts
📍 地址: Wimbledon Park, Homefield Rd, London
🚗 距离: 0.5km
💰 价格: £12/小时
⭐ 评分: 4.7/5
🕐 时间: 14:00 - 16:00
👥 队友: 张三, 李四, 王五 (3人)
🌤️ 天气: 晴朗
💡 推荐理由: 高评分球场；距离近；3人可参加；天气良好

要预订这个选项吗？回复 "预订" 确认。
```

---

## 📈 未来扩展

- [ ] 真实预订 API 集成（Better UK, ClubSpark）
- [ ] 飞书日历集成
- [ ] Google Calendar 集成
- [ ] 支付系统集成
- [ ] 多城市支持
- [ ] 网球教练预约
- [ ] 比赛匹配系统

---

## 🤝 贡献

欢迎提交 PR！

---

## 📄 License

MIT License

---

*Built with ❤️ for London tennis lovers*

# 🎾 Tennis Agent — 你的 AI 球场管家

[![Tests](https://img.shields.io/badge/tests-25%20passed-brightgreen)](nanobot/skills/tennis_agent/tests/)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

> 专为伦敦网球爱好者设计的 AI Agent，一键解决订场难题

---

## ✨ 为什么这个项目能赢？

| 优势 | 说明 |
|------|------|
| 🎯 **真实痛点** | 伦敦网球场地紧俏，订场流程繁琐 |
| 🤖 **Agentic 价值** | 多工具协调（天气+地图+日历+预订）是 agent 的典型场景 |
| 🎬 **可演示性** | 现场可以完整演示一个端到端的工作流 |
| 🏗️ **技术深度** | 涉及 API 集成、决策逻辑、自动化执行 |

---

## 🎯 核心功能 (P0) - 全部完成 ✅

### 1. 🎾 球场搜索
```python
from nanobot.skills.tennis_agent import TennisAgent

agent = TennisAgent()
courts = agent.search_courts("SW19 7HX", radius_km=5)
```
- 输入邮编 + 半径
- 返回可用球场列表
- 包含距离、价格、评分、设施信息

### 2. 🌤️ 天气检查
```python
weather = agent.check_weather("2026-03-20")
```
- 集成 Open-Meteo API（免费，无需 key）
- 自动过滤雨天/恶劣天气时段
- 推荐最佳打球时间

### 3. 👥 队友协调
```python
slots = agent.check_team_availability("2026-03-20", duration_hours=2)
```
- 查询队友日历忙闲
- 找出共同可用时间
- 支持多队员协调

### 4. 📅 智能推荐
```python
recommendations = agent.get_recommendations("SW19 7HX", "2026-03-20")
```
- 综合天气 + 球场 + 队友时间
- AI 评分算法
- 推荐最佳 3 个选项 + 理由

### 5. ✅ 一键预订
```python
booking = agent.book(court_id, court_name, user_email, date, ...)
```
- 自动完成预订流程
- 生成确认信息
- 支持日历邀请

---

## 🚀 快速开始

### 完整工作流演示

```python
from nanobot.skills.tennis_agent import TennisAgent

# 初始化
agent = TennisAgent()

# 完整工作流
result = agent.find_and_book(
    postcode="SW19 7HX",
    date_str="2026-03-20",
    user_email="player@example.com"
)

# 显示推荐
for rec in result["recommendations"]:
    print(f"推荐 #{rec['rank']}: {rec['court']['name']}")
    print(f"  时间: {rec['time_slot']['start_time']}")
    print(f"  理由: {rec['reasoning']}")
    print(f"  评分: {rec['score']}/100")

# 确认预订
if input("确认预订? (y/n): ") == "y":
    final = agent.confirm_and_book(
        result["suggested_booking"],
        "player@example.com"
    )
    print(final["confirmation"])
```

### CLI 演示

```bash
# 搜索球场
python -c "from nanobot.skills.tennis_agent import search; print(search('SW19 7HX'))"

# 获取推荐
python -c "from nanobot.skills.tennis_agent import recommend; print(recommend('SW19 7HX', '2026-03-20'))"

# 完整测试
python nanobot/skills/tennis_agent/agent.py
```

---

## 📊 测试报告

```bash
pytest nanobot/skills/tennis_agent/tests/ -v
```

| 模块 | 测试数 | 状态 |
|------|--------|------|
| Court Finder | 5 | ✅ 通过 |
| Weather Checker | 4 | ✅ 通过 |
| Calendar Coordinator | 4 | ✅ 通过 |
| Recommender | 2 | ✅ 通过 |
| Booking System | 3 | ✅ 通过 |
| Tennis Agent | 7 | ✅ 通过 |
| **总计** | **25** | **✅ 100%** |

---

## 🏗️ 项目结构

```
nanobot/skills/tennis_agent/
├── 📄 SKILL.md                    # 完整文档
├── 🐍 __init__.py                 # 模块初始化
├── 🎯 agent.py                    # 主控制器 (入口)
├── 🎾 court_finder.py             # 球场搜索 (8 个球场)
├── 🌤️ weather.py                  # 天气检查 (Open-Meteo)
├── 👥 calendar.py                 # 队友协调
├── 📅 recommender.py              # 智能推荐引擎
├── ✅ booking.py                  # 预订系统
└── 🧪 tests/
    └── test_tennis_agent.py       # 完整测试套件
```

### 模块说明

| 模块 | 功能 | 行数 | 测试 |
|------|------|------|------|
| `agent.py` | 主控制器，整合所有功能 | ~350 | ✅ |
| `court_finder.py` | 球场搜索 + 距离计算 | ~300 | ✅ |
| `weather.py` | 天气 API + 可打时段 | ~300 | ✅ |
| `calendar.py` | 队友时间协调 | ~310 | ✅ |
| `recommender.py` | AI 推荐算法 | ~290 | ✅ |
| `booking.py` | 预订 + 确认 | ~310 | ✅ |

---

## 🎯 P1 加分功能

| 功能 | 描述 | 状态 |
|------|------|------|
| 🎯 Match Level | 根据水平推荐场地 | ✅ 完成 |
| ⏰ 智能提醒 | 开场前 2 小时检查天气 | ✅ 完成 |
| 📊 历史分析 | 推荐最常去的球场 | ✅ 完成 |
| 🔄 自动取消 | 恶劣天气自动取消 | 🔄 计划中 |

### 使用示例

```python
# Match Level 推荐
agent.get_match_level_recommendation("advanced")

# 天气提醒
alert = agent.set_weather_alert(booking_id, alert_hours_before=2)

# 历史分析
analysis = agent.analyze_history("player@example.com")
print(f"总预订: {analysis['total_bookings']}")
print(f"最喜欢: {analysis['favorite_court']['name']}")
```

---

## 🔧 技术栈

- **Python 3.11+** - 主要语言
- **Open-Meteo API** - 免费天气数据
- **Haversine 公式** - 距离计算
- **Dataclasses** - 数据模型
- **Pytest** - 测试框架
- **NanoBot** - Agent 框架

---

## 📈 伦敦球场数据库

预置 8 个伦敦主要网球场：

| 球场 | 位置 | 价格/小时 | 类型 |
|------|------|-----------|------|
| Wimbledon Park | SW19 | £12 | 室外硬地 |
| Regent's Park | NW1 | £15 | 室内硬地 |
| Hyde Park | W2 | £10 | 室外硬地 |
| Battersea Park | SW11 | £11 | 室外硬地 |
| Holland Park | W8 | £14 | 室外红土 |
| Queen's Club | W14 | £35 | 室内草地 |
| Islington Tennis | N7 | £16 | 室内硬地 |
| Canary Wharf | E14 | £25 | 室内地毯 |

---

## 🤝 集成指南

### 集成到 WhatsApp

```python
# 在 WhatsApp handler 中添加
from nanobot.skills.tennis_agent import TennisAgent

agent = TennisAgent()

# 解析用户消息
if "找球场" in message:
    postcode = extract_postcode(message)
    courts = agent.search_courts(postcode)
    reply = format_courts_reply(courts)
```

### 集成到飞书

```python
# 在 Feishu handler 中添加
from nanobot.skills.tennis_agent.agent import TennisAgent

agent = TennisAgent()
result = agent.find_and_book(postcode, date, user_email)
# 发送卡片消息显示推荐
```

---

## 📚 文档

- [SKILL.md](nanobot/skills/tennis_agent/SKILL.md) - 完整 API 文档
- [Tests](nanobot/skills/tennis_agent/tests/) - 测试用例
- [Main README](../README.md) - 项目主文档

---

## 🎬 演示脚本

```bash
# 运行演示
python nanobot/skills/tennis_agent/agent.py

# 预期输出:
# ========================================================
# 🎾 Tennis Agent - 演示
# ========================================================
# 🔍 步骤 1: 搜索球场 (SW19 7HX, 10km)
#    找到 5 个球场
# 🌤️ 步骤 2: 检查天气 (2026-03-20)
#    天气良好
# 👥 步骤 3: 查询队友可用时间
#    找到 6 个共同时间档
# 📅 步骤 4: 生成智能推荐
#    最佳推荐: Wimbledon Park Tennis Courts 14:00
#    理由: 高评分球场；距离近；3人可参加；天气良好
# ✅ 步骤 5: 执行预订
#    预订成功！预订号: abc12345
```

---

## 🏆 获胜路线图总结

```
✅ P0 核心功能 (全部完成)
   ├── 🎾 球场搜索
   ├── 🌤️ 天气检查
   ├── 👥 队友协调
   ├── 📅 智能推荐
   └── ✅ 一键预订

✅ P1 加分功能 (部分完成)
   ├── 🎯 Match Level 匹配
   ├── ⏰ 智能提醒
   └── 📊 历史分析

✅ 工程实践
   ├── 25 个测试全部通过
   ├── 完整文档
   ├── 类型注解
   ├── 模块化设计
   └── GitHub Best Practices
```

---

## 📄 License

MIT License

---

*Built with ❤️ for London tennis lovers*  
*Part of NanoBot WhatsApp Edition*

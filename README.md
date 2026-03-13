# NanoBot WhatsApp Edition

基于 [HKUDS/nanobot](https://github.com/HKUDS/nanobot) 的 WhatsApp AI 助手。

## Features

- 🤖 基于 NanoBot 的超轻量级 AI Agent（比 OpenClaw 少 99% 代码）
- 💬 WhatsApp 作为 UI 界面
- 🧠 支持多种 LLM Provider (OpenRouter, Anthropic, OpenAI, DeepSeek, etc.)
- 📱 扫码即可连接 WhatsApp
- 🔧 支持 MCP (Model Context Protocol)
- ⏰ 支持定时任务 (Cron)
- 🧩 支持 Skill 扩展

## Quick Start

### 1. 安装

```bash
# 克隆仓库
git clone https://github.com/taocaopa/nanobot-whatsapp.git
cd nanobot-whatsapp

# 安装
pip install -e .
```

### 2. 初始化

```bash
nanobot onboard
```

### 3. 配置 API Key

编辑 `~/.nanobot/config.json`:

```json
{
  "providers": {
    "openrouter": {
      "apiKey": "sk-or-v1-xxx"
    }
  },
  "agents": {
    "defaults": {
      "model": "anthropic/claude-opus-4-5",
      "provider": "openrouter"
    }
  }
}
```

> 获取 API Key: https://openrouter.ai/keys

### 4. 连接 WhatsApp

```bash
nanobot channels login
# 使用 WhatsApp 扫描二维码
```

### 5. 启动服务

```bash
# 终端 1 - 保持 WhatsApp 连接
nanobot channels login

# 终端 2 - 启动 Gateway
nanobot gateway
```

## 配置 WhatsApp

编辑 `~/.nanobot/config.json`:

```json
{
  "channels": {
    "whatsapp": {
      "enabled": true,
      "allowFrom": ["+86xxxxxxxxxxx"]
    }
  }
}
```

- `allowFrom`: 允许访问的手机号码列表，使用 `["*"]` 允许所有人

## 支持的 LLM Providers

| Provider | 说明 |
|----------|------|
| OpenRouter | 推荐，支持所有模型 |
| Anthropic | Claude 直接 |
| OpenAI | GPT 直接 |
| DeepSeek | DeepSeek 直接 |
| Moonshot | Kimi |
| Ollama | 本地模型 |
| vLLM | 本地 OpenAI 兼容服务 |

## Development

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -e ".[dev]"

# 代码格式化
black nanobot_whatsapp/
ruff check nanobot_whatsapp/

# 运行测试
pytest
```

## Project Structure

```
nanobot-whatsapp/
├── nanobot/              # NanoBot 核心代码
│   ├── agent/            # AI Agent 核心逻辑
│   ├── channels/         # 聊天渠道（包含 WhatsApp）
│   ├── providers/        # LLM Provider
│   └── ...
├── nanobot_whatsapp/     # WhatsApp 定制扩展
├── bridge/               # WhatsApp Bridge（Node.js）
├── tests/                # 测试文件
├── docs/                 # 文档
└── scripts/              # 工具脚本
```

## Docker 部署

```bash
# 构建镜像
docker build -t nanobot-whatsapp .

# 初始化配置
docker run -v ~/.nanobot:/root/.nanobot --rm nanobot-whatsapp onboard

# 编辑配置后启动
docker run -v ~/.nanobot:/root/.nanobot -p 18790:18790 nanobot-whatsapp gateway
```

## 上游项目

- [HKUDS/nanobot](https://github.com/HKUDS/nanobot) - 原始 NanoBot 项目
- [OpenClaw](https://github.com/openclaw/openclaw) - 原始 OpenClaw 项目

## License

MIT License

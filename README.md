# NanoBot WhatsApp Edition

基于 [HKUDS/nanobot](https://github.com/HKUDS/nanobot) 的 WhatsApp AI 助手。

## Features

- 🤖 基于 NanoBot 的超轻量级 AI Agent
- 💬 WhatsApp 作为 UI 界面
- 🧠 支持多种 LLM Provider
- 📱 扫码即可连接 WhatsApp

## Quick Start

### 1. Install

```bash
pip install -e .
```

### 2. Initialize

```bash
nanobot onboard
```

### 3. Link WhatsApp

```bash
nanobot channels login
# 使用 WhatsApp 扫描二维码
```

### 4. Configure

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
  },
  "channels": {
    "whatsapp": {
      "enabled": true,
      "allowFrom": ["+86xxxxxxxxxxx"]
    }
  }
}
```

### 5. Run

```bash
# 终端 1 - 保持 WhatsApp 连接
nanobot channels login

# 终端 2 - 启动 Gateway
nanobot gateway
```

## Development

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest
```

## Project Structure

```
nanobot-whatsapp/
├── nanobot/          # NanoBot 核心代码
├── tests/            # 测试
├── docs/             # 文档
└── scripts/          # 工具脚本
```

## License

MIT License

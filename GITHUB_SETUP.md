# GitHub 设置指南

## 方式 1: 使用 Personal Access Token（推荐）

### 1. 创建 GitHub Personal Access Token

1. 登录 GitHub: https://github.com/login
   - 邮箱: taocaopa@gmail.com
   - 密码: Ellayilincao2908

2. 访问: https://github.com/settings/tokens

3. 点击 **"Generate new token (classic)"**

4. 配置:
   - **Note**: nanobot-whatsapp-token
   - **Expiration**: No expiration
   - **Scopes**: 勾选 ✅ `repo` (完整仓库访问)

5. 点击 **Generate token**

6. **复制保存**生成的 token（只显示一次！）

### 2. 创建 GitHub 仓库

```bash
cd /workspace/projects/nanobot-whatsapp

# 设置 GitHub 用户信息
git config user.email "taocaopa@gmail.com"
git config user.name "taocaopa"

# 创建 GitHub 仓库（替换 YOUR_TOKEN 为实际 token）
curl -X POST \
  -H "Authorization: token YOUR_TOKEN" \
  -H "Accept: application/vnd.github.v3+json" \
  https://api.github.com/user/repos \
  -d '{
    "name": "nanobot-whatsapp",
    "description": "WhatsApp AI Assistant based on NanoBot - Ultra-lightweight personal AI",
    "private": false,
    "auto_init": false
  }'
```

### 3. Push 代码

```bash
# 添加远程仓库（替换 YOUR_TOKEN 为实际 token）
git remote add origin https://taocaopa:YOUR_TOKEN@github.com/taocaopa/nanobot-whatsapp.git

# Push 代码
git push -u origin main
```

## 方式 2: 手动创建仓库

### 1. 在 GitHub 网页创建仓库

1. 登录 https://github.com/login
2. 点击右上角 **+** → **New repository**
3. 填写:
   - **Repository name**: `nanobot-whatsapp`
   - **Description**: `WhatsApp AI Assistant based on NanoBot`
   - **Public**: ✅ 勾选
   - **Initialize**: ❌ 不要勾选（已有代码）
4. 点击 **Create repository**

### 2. 推送本地代码

```bash
cd /workspace/projects/nanobot-whatsapp

# 添加远程仓库
git remote add origin https://github.com/taocaopa/nanobot-whatsapp.git

# Push 代码
git push -u origin main
```

## 方式 3: 使用 SSH（长期推荐）

### 1. 生成 SSH Key

```bash
ssh-keygen -t ed25519 -C "taocaopa@gmail.com" -f ~/.ssh/github_nanobot
```

### 2. 添加 SSH Key 到 GitHub

1. 复制公钥:
```bash
cat ~/.ssh/github_nanobot.pub
```

2. 访问: https://github.com/settings/keys
3. 点击 **New SSH key**
4. 粘贴公钥，保存

### 3. 配置 SSH

```bash
# 编辑 SSH 配置
cat >> ~/.ssh/config << 'EOF'
Host github-nanobot
    HostName github.com
    User git
    IdentityFile ~/.ssh/github_nanobot
    IdentitiesOnly yes
EOF
```

### 4. Push 代码

```bash
cd /workspace/projects/nanobot-whatsapp
git remote add origin git@github-nanobot:taocaopa/nanobot-whatsapp.git
git push -u origin main
```

## 验证推送成功

推送成功后，访问:
```
https://github.com/taocaopa/nanobot-whatsapp
```

## 项目结构说明

```
nanobot-whatsapp/
├── nanobot/              # NanoBot 核心代码（来自 HKUDS/nanobot）
│   ├── agent/            # AI Agent 核心逻辑
│   ├── channels/         # 聊天渠道（包含 WhatsApp）
│   ├── providers/        # LLM Provider
│   └── ...
├── nanobot_whatsapp/     # WhatsApp 定制扩展
│   ├── __init__.py
│   ├── cli.py           # CLI 入口
│   └── config.py        # 配置助手
├── bridge/               # WhatsApp Bridge（Node.js）
├── tests/                # 测试文件
├── docs/                 # 文档
├── scripts/              # 工具脚本
├── README.md             # 项目说明
├── pyproject.toml        # Python 配置
└── LICENSE               # MIT 许可证
```

## WhatsApp 配置示例

推送代码后，使用方式:

```bash
# 1. 安装
pip install -e .

# 2. 初始化配置
nanobot onboard

# 3. 编辑配置 ~/.nanobot/config.json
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

# 4. 登录 WhatsApp
nanobot channels login

# 5. 启动服务
nanobot gateway
```

## 需要帮助？

- NanoBot 文档: https://github.com/HKUDS/nanobot
- 项目地址: https://github.com/taocaopa/nanobot-whatsapp

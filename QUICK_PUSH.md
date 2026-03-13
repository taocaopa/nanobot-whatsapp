# 🚀 快速推送到 GitHub

## 方法 1: 使用 Auto-Push 脚本（推荐）

### 1. 获取 GitHub Personal Access Token

1. 登录 https://github.com/login
   - 邮箱: `taocaopa@gmail.com`
   - 密码: `Ellayilincao2908`

2. 访问 https://github.com/settings/tokens

3. 点击 **"Generate new token (classic)"**

4. 配置:
   - **Note**: `nanobot-whatsapp-token`
   - **Expiration**: No expiration
   - **Scopes**: ✅ 勾选 `repo`

5. 点击 **Generate token** 并复制

### 2. 运行自动推送脚本

```bash
cd /workspace/projects/nanobot-whatsapp

# 设置 Token 并运行脚本
export GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxx
bash scripts/auto-push.sh
```

脚本会自动：
- ✅ 验证 Token
- ✅ 创建 GitHub 仓库（如果不存在）
- ✅ 配置 Git
- ✅ 推送代码

## 方法 2: 手动设置

### 1. 创建 GitHub Token

同上步骤 1

### 2. 手动推送

```bash
cd /workspace/projects/nanobot-whatsapp

# 配置 Git
git config user.email "taocaopa@gmail.com"
git config user.name "taocaopa"

# 添加远程仓库（替换 YOUR_TOKEN）
git remote add origin https://taocaopa:YOUR_TOKEN@github.com/taocaopa/nanobot-whatsapp.git

# 推送
git push -u origin main
```

### 3. 如果仓库不存在，先创建：

```bash
# 创建仓库
curl -X POST \
  -H "Authorization: token YOUR_TOKEN" \
  -H "Accept: application/vnd.github.v3+json" \
  https://api.github.com/user/repos \
  -d '{
    "name": "nanobot-whatsapp",
    "description": "WhatsApp AI Assistant based on NanoBot",
    "private": false
  }'
```

## 方法 3: 网页手动创建

### 1. 创建仓库

1. 登录 GitHub
2. 点击右上角 **+** → **New repository**
3. 填写:
   - **Repository name**: `nanobot-whatsapp`
   - **Description**: `WhatsApp AI Assistant based on NanoBot`
   - **Public**: ✅
   - **Initialize**: ❌ 不勾选
4. 点击 **Create repository**

### 2. 推送代码

```bash
cd /workspace/projects/nanobot-whatsapp
git remote add origin https://github.com/taocaopa/nanobot-whatsapp.git
git push -u origin main
```

## ✅ 验证成功

推送成功后访问：
```
https://github.com/taocaopa/nanobot-whatsapp
```

## 🔑 Token 权限说明

需要 `repo` 权限包括：
- ✅ 创建仓库
- ✅ 推送代码
- ✅ 创建 Release
- ✅ 管理 Issues

## 🆘 常见问题

**Q: 推送失败，提示 403**
A: Token 权限不足，重新生成 token 并勾选 `repo`

**Q: 推送失败，提示 404**
A: 仓库不存在，先创建仓库

**Q: 提示 Authentication failed**
A: Token 无效或过期，重新生成

## 📁 当前代码状态

```bash
# 查看提交历史
cd /workspace/projects/nanobot-whatsapp
git log --oneline

# 当前提交：
# 7e386b2 Add GitHub auto-push script
# 6b8e743 Add development tooling and documentation
# 8acbc28 Add GitHub setup guide and documentation
# 949a451 Initial commit: NanoBot WhatsApp Edition
```

项目已准备就绪，等待 push 到 GitHub！🎉

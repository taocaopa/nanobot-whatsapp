#!/bin/bash
# GitHub Auto-Setup Script for taocaopa/nanobot-whatsapp
# 邮箱: taocaopa@gmail.com
# 自动创建仓库并推送代码

set -e

REPO_NAME="nanobot-whatsapp"
GITHUB_USER="taocaopa"
EMAIL="taocaopa@gmail.com"
PROJECT_DIR="/workspace/projects/nanobot-whatsapp"

echo "🚀 NanoBot WhatsApp - GitHub 自动设置"
echo "======================================"
echo "仓库: $GITHUB_USER/$REPO_NAME"
echo "邮箱: $EMAIL"
echo ""

# 检查 GitHub Token
if [ -z "$GITHUB_TOKEN" ]; then
    echo "⚠️  未找到 GITHUB_TOKEN 环境变量"
    echo ""
    echo "请按以下步骤获取 Token:"
    echo "1. 访问 https://github.com/settings/tokens"
    echo "2. 点击 'Generate new token (classic)'"
    echo "3. 勾选 'repo' 权限"
    echo "4. 复制生成的 token"
    echo ""
    echo "然后运行: export GITHUB_TOKEN=你的_token"
    echo ""
    exit 1
fi

echo "✅ GitHub Token 已设置"
echo ""

# 验证 Token
echo "🔍 验证 GitHub Token..."
USER_INFO=$(curl -s -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user)
if echo "$USER_INFO" | grep -q "login"; then
    LOGIN=$(echo "$USER_INFO" | grep '"login"' | head -1 | cut -d'"' -f4)
    echo "✅ Token 有效，用户: $LOGIN"
else
    echo "❌ Token 无效，请检查"
    exit 1
fi
echo ""

# 检查仓库是否已存在
echo "🔍 检查仓库是否存在..."
REPO_CHECK=$(curl -s -o /dev/null -w "%{http_code}" \
    -H "Authorization: token $GITHUB_TOKEN" \
    https://api.github.com/repos/$GITHUB_USER/$REPO_NAME)

if [ "$REPO_CHECK" = "200" ]; then
    echo "⚠️  仓库已存在: https://github.com/$GITHUB_USER/$REPO_NAME"
else
    # 创建仓库
    echo "📝 创建 GitHub 仓库..."
    curl -X POST \
        -H "Authorization: token $GITHUB_TOKEN" \
        -H "Accept: application/vnd.github.v3+json" \
        https://api.github.com/user/repos \
        -d "{
            \"name\": \"$REPO_NAME\",
            \"description\": \"WhatsApp AI Assistant based on NanoBot - Ultra-lightweight personal AI\",
            \"private\": false,
            \"auto_init\": false,
            \"topics\": [\"whatsapp\", \"ai\", \"assistant\", \"nanobot\", \"chatbot\", \"llm\"]
        }" > /tmp/repo_create.json
    
    if [ $? -eq 0 ]; then
        echo "✅ 仓库创建成功!"
        echo "   URL: https://github.com/$GITHUB_USER/$REPO_NAME"
    else
        echo "❌ 仓库创建失败"
        exit 1
    fi
fi
echo ""

# 配置 Git
echo "⚙️  配置 Git..."
cd "$PROJECT_DIR"
git config user.email "$EMAIL"
git config user.name "$GITHUB_USER"
echo "✅ Git 配置完成"
echo ""

# 检查远程仓库
echo "🔗 检查远程仓库..."
if git remote get-url origin 2>/dev/null; then
    echo "📝 更新远程仓库 URL..."
    git remote set-url origin "https://${GITHUB_TOKEN}@github.com/${GITHUB_USER}/${REPO_NAME}.git"
else
    echo "📝 添加远程仓库..."
    git remote add origin "https://${GITHUB_TOKEN}@github.com/${GITHUB_USER}/${REPO_NAME}.git"
fi
echo "✅ 远程仓库配置完成"
echo ""

# 推送代码
echo "🚀 推送代码到 GitHub..."
git branch -M main
git push -u origin main --force

if [ $? -eq 0 ]; then
    echo ""
    echo "======================================"
    echo "✅ 成功! 代码已推送到 GitHub"
    echo "======================================"
    echo ""
    echo "🌐 仓库地址: https://github.com/$GITHUB_USER/$REPO_NAME"
    echo ""
    echo "📋 下一步:"
    echo "   1. 访问仓库查看代码"
    echo "   2. 设置 Secrets (如果需要 CI/CD)"
    echo "   3. 启用 GitHub Actions"
    echo ""
else
    echo ""
    echo "❌ 推送失败，请检查错误信息"
    exit 1
fi

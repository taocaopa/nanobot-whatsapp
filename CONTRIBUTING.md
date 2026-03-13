# Contributing to NanoBot WhatsApp

感谢你的贡献！

## Development Setup

```bash
# 克隆仓库
git clone https://github.com/taocaopa/nanobot-whatsapp.git
cd nanobot-whatsapp

# 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -e ".[dev]"
```

## Code Style

- 使用 Black 格式化代码
- 使用 Ruff 进行代码检查
- 遵循 PEP 8 规范

```bash
# 格式化
make format

# 检查
make lint
```

## Testing

```bash
make test
```

## Commit Messages

使用清晰的提交信息：

```
feat: 添加新功能
fix: 修复 bug
docs: 更新文档
refactor: 重构代码
test: 添加测试
chore: 其他更改
```

## Pull Request Process

1. Fork 仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. Push 到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

# FinDaily · 财经日报

个人使用的财经新闻聚合网站，仿 AIHOT 刊物风。聚合 6 个英文财经媒体，DeepSeek 自动生成中文标题 + 一句点评 + 分类，每日更新，部署到 GitHub Pages。

新闻源：Channel News Asia、The Straits Times、The Business Times、The Wall Street Journal、The Economist、Financial Times。

## 目录

见 [AGENTS.md](AGENTS.md)。

## 本地运行

```bash
# 1. 安装依赖
python -m pip install -r requirements.txt

# 2. 设置 DeepSeek API key
export DEEPSEEK_API_KEY="sk-xxx"   # Windows Git Bash 用 export；PowerShell 用 $env:DEEPSEEK_API_KEY="sk-xxx"

# 3. 跑流水线（抓取 → 摘要 → 复制数据）
bash scripts/run.sh

# 4. 本地预览
cd site && python -m http.server 8000
# 浏览器打开 http://localhost:8000
```

## 部署到 GitHub Pages

1. 在 GitHub 新建仓库，把本项目推上去。
2. 仓库 Settings → Secrets and variables → Actions，添加 secret `DEEPSEEK_API_KEY`。
3. 仓库 Settings → Pages → Source 选 **GitHub Actions**。
4. 到 Actions 页手动跑一次 `Daily Update`，或等每天 UTC 00:00（新加坡 08:00）自动跑。

## 数据合规

只抓公开 RSS/网页的标题与链接，不抓任何付费全文，不碰 NUS 图书馆授权内容。全文请点击原文，用你自己的订阅或 NUS 图书馆权限阅读。

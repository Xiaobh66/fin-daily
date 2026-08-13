#!/usr/bin/env bash
# 一键流水线：抓取 → AI 摘要 → 复制到站点数据目录
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> [1/3] 抓取公开 RSS 标题"
python fetcher/fetch.py

echo "==> [2/3] DeepSeek 摘要 + 归类"
python ai/summarize.py

echo "==> [3/3] 复制 items.json 到 site/data"
mkdir -p site/data
cp data/items.json site/data/items.json

echo ""
echo "==> 完成。本地预览：cd site && python -m http.server 8000"

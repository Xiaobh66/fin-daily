# AGENTS.md — 财经新闻聚合日报

个人使用的财经新闻聚合网站，仿 AIHOT 刊物风。聚合 6 个英文财经媒体，AI 生成中文标题 + 一句点评，每日更新，部署到 GitHub Pages。

## 目录结构

```
news-daily/                 # 项目根（本目录即根，不再嵌套）
├── AGENTS.md               # 本文件
├── README.md               # 使用说明
├── .gitignore
├── requirements.txt        # Python 依赖
├── fetcher/
│   ├── sources.json        # 源配置（slug、名称、RSS 地址）
│   └── fetch.py            # 抓取：RSS/网页 → data/raw.json
├── ai/
│   └── summarize.py        # DeepSeek：raw.json → data/items.json
├── data/                   # 中间数据（生成物，不提交）
│   ├── raw.json
│   └── items.json
├── site/                   # 静态站（部署内容）
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── data/items.json     # 由 data/items.json 复制而来
├── scripts/
│   └── run.sh              # 一键流水线：抓取→摘要→复制→（本地预览）
└── .github/workflows/
    └── daily.yml           # 每日 cron 抓取 + 部署
```

## 命名约定

- Python 文件 `snake_case`；JSON 字段 `snake_case`。
- 每个源一个 `slug`（小写英文，如 `cna`、`straits_times`、`business_times`、`wsj`、`economist`、`ft`）。
- 数据文件统一放 `data/`，只有 `site/data/items.json` 会被部署。

## 数据流

```
fetcher/fetch.py  →  data/raw.json
ai/summarize.py   →  data/items.json
scripts/run.sh    →  复制 items.json 到 site/data/  →  本地预览 / 部署
```

## 数据 schema

`raw.json`（fetch 输出）：`[{ "slug", "title", "url", "source", "published" }]`

`items.json`（AI 输出，网站消费）：按日期分组，每条含
`{ "slug", "source", "title_en", "title_zh", "summary", "category", "url" }`

分类固定 5 类：`markets`（市场）、`macro`（宏观）、`companies`（公司）、`tech`（科技）、`opinion`（观点）。

## 运行命令

```bash
# 本地跑通流水线（需先设置 DEEPSEEK_API_KEY 环境变量）
bash scripts/run.sh

# 只抓取不摘要
python fetcher/fetch.py

# 只摘要（读 data/raw.json）
python ai/summarize.py
```

## 红线

- **DeepSeek API key 只能从环境变量 `DEEPSEEK_API_KEY` 读取**，严禁写入任何代码、JSON 或 commit；部署用 GitHub Actions secrets。
- **只抓公开 RSS/网页的标题 + 链接**，不抓任何付费全文，不碰 NUS 图书馆授权内容。
- 不在 `data/`、`.env`、key 等敏感文件里硬编码任何凭据。

## 清理规则

- `data/` 下均为生成物，可随时删除重跑。
- `site/data/items.json` 是部署数据，由脚本生成，不手改。
- 改动源配置只改 `fetcher/sources.json`，不要改 `fetch.py` 里的硬编码地址。

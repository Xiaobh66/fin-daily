"""抓取 6 个新闻源的 RSS，输出统一 JSON 中间数据 data/raw.json。

只抓公开 RSS 的标题 + 链接 + 发布时间，不抓全文。
- 普通 RSS：直接用官方 feed。
- Google News 聚合（WSJ 官方 RSS 已停用）：用 news.google.com 搜索 RSS 兜底，
  并清理标题尾部 " - 来源名" 后缀。
"""
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import feedparser

ROOT = Path(__file__).resolve().parent.parent
SOURCES_PATH = ROOT / "fetcher" / "sources.json"
OUT_PATH = ROOT / "data" / "raw.json"

DEFAULT_MAX_AGE_HOURS = 48
MAX_PER_SOURCE = 25

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"


def parse_published(entry) -> datetime | None:
    for key in ("published_parsed", "updated_parsed"):
        t = entry.get(key)
        if t:
            return datetime.fromtimestamp(time.mktime(t), tz=timezone.utc)
    return None


def clean_title(entry) -> str:
    """清理标题，重点处理 Google News 的 " - 来源名" 后缀。"""
    title = (entry.get("title") or "").strip()
    link = entry.get("link") or ""
    if "news.google.com" in link:
        src = entry.get("source") or {}
        src_title = (src.get("title") or "").strip()
        if src_title:
            suffix = f" - {src_title}"
            if title.endswith(suffix):
                title = title[: -len(suffix)].strip()
    return title


def load_sources() -> list[dict]:
    with open(SOURCES_PATH, encoding="utf-8") as f:
        return json.load(f)


def fetch_source(source: dict) -> list[dict]:
    max_age = source.get("max_age_hours", DEFAULT_MAX_AGE_HOURS)
    cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age)

    items: dict[str, dict] = {}
    for feed_url in source["feeds"]:
        try:
            parsed = feedparser.parse(feed_url, agent=USER_AGENT)
        except Exception as exc:
            print(f"  [!] {source['slug']} feed 解析失败: {feed_url} -> {exc}", file=sys.stderr)
            continue

        for entry in parsed.entries:
            link = entry.get("link") or ""
            title = clean_title(entry)
            published = parse_published(entry)
            if not link or not title:
                continue
            if published and published < cutoff:
                continue
            existing = items.get(link)
            if existing is None or (
                published and (not existing["published"] or published < existing["published"])
            ):
                items[link] = {
                    "slug": source["slug"],
                    "source": source["name"],
                    "title": title,
                    "url": link,
                    "published": published.isoformat() if published else None,
                }
    return list(items.values())


def main() -> None:
    sources = load_sources()
    all_items: list[dict] = []

    for source in sources:
        print(f"[fetch] {source['slug']} ...")
        items = fetch_source(source)
        items.sort(key=lambda x: x.get("published") or "", reverse=True)
        items = items[:MAX_PER_SOURCE]
        all_items.extend(items)
        print(f"         -> {len(items)} 条")

    all_items.sort(key=lambda x: x.get("published") or "", reverse=True)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(all_items, f, ensure_ascii=False, indent=2)

    print(f"\n[done] 共 {len(all_items)} 条 -> {OUT_PATH}")


if __name__ == "__main__":
    main()

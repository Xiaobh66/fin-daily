"""用 DeepSeek 对抓取的英文标题做中文翻译 + 一句点评 + 自动归类。

输入 data/raw.json，输出 data/items.json（网站消费）。
API key 从环境变量 DEEPSEEK_API_KEY 读取，严禁硬编码。
"""
import json
import os
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "raw.json"
OUT_PATH = ROOT / "data" / "items.json"

API_URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"
BATCH_SIZE = 20

SGT = timezone(timedelta(hours=8))

CATEGORIES = {
    "markets": "市场",
    "macro": "宏观",
    "companies": "公司",
    "tech": "科技",
    "opinion": "观点",
    "skip": "跳过",  # 与财经/商业/科技/宏观无关的内容，将被过滤
}

SYSTEM_PROMPT = (
    "你是一名财经新闻编辑。我会给你一批英文新闻标题（JSON 数组），"
    "请逐条返回一个等长的 JSON 数组，每项只含三个字段：\n"
    '  "title_zh": 中文标题（准确翻译，公司名/人名保留英文，如 Nvidia、DeepSeek）\n'
    '  "summary": 一句话点评（20-40 字，点出对金融/投资者的意义或看点，只基于标题信息，不要编造正文细节）\n'
    '  "category": 六选一：markets / macro / companies / tech / opinion / skip\n'
    "分类标准：markets=股债汇大宗等市场行情；macro=经济政策央行地缘；companies=企业财报并购人事；"
    "tech=科技公司AI创新；opinion=评论专栏观点；"
    "skip=与财经、商业、科技、宏观经济完全无关的内容（如纯体育赛事、娱乐八卦、天气、纯社会新闻）。\n"
    '严格只输出一个 JSON 对象，形如 {"items": [ {...}, {...} ] }，每项顺序与输入一一对应。'
    "不要 markdown 代码块，不要任何解释文字。"
)


def get_api_key() -> str:
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key:
        print("[error] 未设置环境变量 DEEPSEEK_API_KEY", file=sys.stderr)
        sys.exit(1)
    return key


def call_deepseek(api_key: str, titles: list[str]) -> list[dict]:
    user_msg = json.dumps(titles, ensure_ascii=False)
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    for attempt in range(3):
        try:
            resp = requests.post(API_URL, json=payload, headers=headers, timeout=120)
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            data = json.loads(content)
            # 兼容模型返回 {"items": [...]} 或直接数组
            if isinstance(data, dict) and "items" in data:
                data = data["items"]
            if isinstance(data, list):
                return data
            raise ValueError(f"模型返回格式异常: {type(data)}")
        except Exception as exc:
            print(f"  [!] DeepSeek 调用失败(第{attempt + 1}次): {exc}", file=sys.stderr)
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))
    return []


def to_sgt_date(published: str | None) -> str:
    if not published:
        return datetime.now(SGT).strftime("%Y-%m-%d")
    dt = datetime.fromisoformat(published)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(SGT).strftime("%Y-%m-%d")


def main() -> None:
    with open(RAW_PATH, encoding="utf-8") as f:
        raw_items = json.load(f)

    if not raw_items:
        print("[done] 无待处理条目", file=sys.stderr)
        sys.exit(0)

    api_key = get_api_key()
    results: list[dict] = []

    batches = [raw_items[i : i + BATCH_SIZE] for i in range(0, len(raw_items), BATCH_SIZE)]
    for idx, batch in enumerate(batches):
        titles = [it["title"] for it in batch]
        print(f"[ai] 批次 {idx + 1}/{len(batches)}，处理 {len(batch)} 条 ...")
        got = call_deepseek(api_key, titles)
        for raw, ai in zip(batch, got):
            category = ai.get("category", "markets")
            if category not in CATEGORIES:
                category = "markets"
            if category == "skip":
                continue
            results.append({
                "slug": raw["slug"],
                "source": raw["source"],
                "title_en": raw["title"],
                "title_zh": ai.get("title_zh", raw["title"]),
                "summary": ai.get("summary", ""),
                "category": category,
                "url": raw["url"],
                "published": raw.get("published"),
                "date": to_sgt_date(raw.get("published")),
            })
        time.sleep(0.5)

    payload = {
        "generated_at": datetime.now(SGT).isoformat(),
        "items": results,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"\n[done] 共 {len(results)} 条 -> {OUT_PATH}")


if __name__ == "__main__":
    main()

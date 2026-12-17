#!/usr/bin/env python3
"""Aggregate recent business, e-commerce and AI headlines from public RSS/Atom feeds."""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "news.json"
NOW = datetime.now(timezone.utc)
CUTOFF = NOW - timedelta(days=14)
MAX_ITEMS = 100

FEEDS = [
    {
        "name": "Google 新闻",
        "category": "跨境电商",
        "url": "https://news.google.com/rss/search?q=%E8%B7%A8%E5%A2%83%E7%94%B5%E5%95%86+when%3A14d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
    },
    {
        "name": "亿邦动力",
        "category": "电商行业",
        "url": "https://news.google.com/rss/search?q=site%3Aebrun.com+when%3A14d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
    },
    {
        "name": "36氪",
        "category": "商业科技",
        "url": "https://news.google.com/rss/search?q=site%3A36kr.com+when%3A14d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
    },
    {
        "name": "Google 新闻",
        "category": "国内电商",
        "url": "https://news.google.com/rss/search?q=%28%E6%B7%98%E5%AE%9D+OR+%E4%BA%AC%E4%B8%9C+OR+%E6%8B%BC%E5%A4%9A%E5%A4%9A+OR+%E6%8A%96%E9%9F%B3%E7%94%B5%E5%95%86+OR+%E7%94%B5%E5%95%86%E5%95%86%E5%AE%B6%29+when%3A14d&hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
    },
    {
        "name": "Google 新闻",
        "category": "AI 官方动态",
        "url": "https://news.google.com/rss/search?q=site%3Ablog.google+AI+when%3A14d&hl=en-US&gl=US&ceid=US:en",
    },
    {
        "name": "OpenAI",
        "category": "AI 官方动态",
        "url": "https://openai.com/news/rss.xml",
    },
    {
        "name": "TechCrunch",
        "category": "AI 行业",
        "url": "https://techcrunch.com/category/artificial-intelligence/feed/",
    },
    {
        "name": "The Verge",
        "category": "AI 行业",
        "url": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
    },
}


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def clean_text(value: str, limit: int = 900) -> str:
    parser = PlainText()
    try:
        parser.feed(value or "")
        text = " ".join(parser.parts)
    except Exception:
        text = value or ""
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].split(":")[-1].lower()


def child_values(element):
    result = {}
    for child in list(element):
        key = local_name(child.tag)
        text = "".join(child.itertext()).strip()
        if key not in result or not result[key]:
            result[key] = text
        if key == "link" and not text and child.attrib.get("href"):
            result["link"] = child.attrib["href"]
    return result


def parse_date(value: str):
    if not value:
        return None
    value = value.strip()
    try:
        dt = parsedate_to_datetime(value)
    except Exception:
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except Exception:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def fetch_feed(feed):
    request = urllib.request.Request(
        feed["url"],
        headers={
            "User-Agent": "PersonalWorkbenchNewsBot/1.0 (+https://github.com/easonsun799/personal-workbench)",
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*",
        },
    )
    with urllib.request.urlopen(request, timeout=25) as response:
        payload = response.read(5 * 1024 * 1024)
    root = ET.fromstring(payload)
    entries = [node for node in root.iter() if local_name(node.tag) in ("item", "entry")]
    items = []
    for entry in entries:
        fields = child_values(entry)
        title = clean_text(fields.get("title", ""), 240)
        link = (fields.get("link") or fields.get("guid") or fields.get("id") or "").strip()
        if not title or not link.startswith(("http://", "https://")):
            continue
        published = (
            fields.get("pubdate")
            or fields.get("published")
            or fields.get("updated")
            or fields.get("date")
            or fields.get("issued")
            or ""
        )
        dt = parse_date(published) or NOW
        if dt < CUTOFF or dt > NOW + timedelta(days=1):
            continue
        summary_raw = (
            fields.get("description")
            or fields.get("summary")
            or fields.get("encoded")
            or fields.get("content")
            or ""
        )
        summary = clean_text(summary_raw, 700)
        source = clean_text(fields.get("source", ""), 80) or feed["name"]
        stable = fields.get("guid") or fields.get("id") or link
        item_id = hashlib.sha1(stable.encode("utf-8", "ignore")).hexdigest()[:20]
        items.append({
            "id": item_id,
            "title": title,
            "summary": summary,
            "url": link,
            "source": source,
            "category": feed["category"],
            "publishedAt": dt.isoformat(timespec="seconds").replace("+00:00", "Z"),
            "read": False,
            "favorite": False,
        })
    return items


def main():
    collected = {}
    successes = 0
    for feed in FEEDS:
        try:
            items = fetch_feed(feed)
            successes += 1
            print(f"[OK] {feed['name']} / {feed['category']}: {len(items)} items")
            for item in items:
                old = collected.get(item["url"])
                if old is None or item["publishedAt"] > old["publishedAt"]:
                    collected[item["url"]] = item
        except Exception as exc:
            print(f"[WARN] {feed['name']} ({feed['url']}): {exc}", file=sys.stderr)

    if successes == 0:
        raise RuntimeError("All news feeds failed; keeping the previous news.json unchanged.")

    previous = {}
    if OUTPUT.exists():
        try:
            previous_data = json.loads(OUTPUT.read_text(encoding="utf-8"))
            for item in previous_data.get("items", []):
                if item.get("url"):
                    previous[item["url"]] = item
        except Exception:
            pass

    merged = []
    for url, item in collected.items():
        old = previous.get(url, {})
        item["read"] = bool(old.get("read", False))
        item["favorite"] = bool(old.get("favorite", False))
        merged.append(item)

    merged.sort(key=lambda item: item["publishedAt"], reverse=True)
    payload = {
        "updatedAt": NOW.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "windowDays": 14,
        "successfulFeeds": successes,
        "items": merged[:MAX_ITEMS],
    }
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {min(len(merged), MAX_ITEMS)} recent items to {OUTPUT}")


if __name__ == "__main__":
    main()

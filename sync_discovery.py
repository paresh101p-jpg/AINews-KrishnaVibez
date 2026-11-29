# -*- coding: utf-8 -*-
"""Instant discovery sync for ainews.krishnavibez.in.

After a new article is written, one call to sync_all() refreshes every
surface Google News / Search / AI crawlers look at:

  news-sitemap.xml  -> only articles published in the last 48 hours
  sitemap.xml       -> full archive with fresh lastmod
  rss.xml           -> latest 50 articles with real publication dates
  api/articles.json -> clean (extensionless) URLs, newest first
  llms.txt          -> latest articles + correct machine-readable endpoints
  llms-full.txt     -> complete machine-readable article archive
  robots.txt        -> all sitemap declarations

No UI, CSS or design file is touched.
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = "https://ainews.krishnavibez.in"
NS_S = "http://www.sitemaps.org/schemas/sitemap/0.9"
NS_N = "http://www.google.com/schemas/sitemap-news/0.9"
NS_I = "http://www.google.com/schemas/sitemap-image/1.1"
NS_ATOM = "http://www.w3.org/2005/Atom"
NS_MEDIA = "http://search.yahoo.com/mrss/"
NS_DC = "http://purl.org/dc/elements/1.1/"
IST = timezone(timedelta(hours=5, minutes=30))
NEWS_WINDOW_HOURS = 48
FEED_LIMIT = 50

for prefix, uri in (("", NS_S), ("news", NS_N), ("image", NS_I),
                    ("atom", NS_ATOM), ("media", NS_MEDIA), ("dc", NS_DC)):
    ET.register_namespace(prefix, uri)


def _text(node):
    return "".join(node.itertext()).strip() if node is not None else ""


def collect_articles(public: Path):
    """Read every generated article and return discovery metadata."""
    out = []
    for path in sorted((public / "articles").glob("*.html")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        blocks = re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', text, re.S)
        node = {}
        for block in blocks:
            try:
                data = json.loads(block.strip())
            except Exception:
                continue
            for item in data.get("@graph", [data]):
                if "NewsArticle" in str(item.get("@type", "")):
                    node = item
                    break
            if node:
                break
        if not node:
            continue
        published = node.get("datePublished") or ""
        try:
            dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
        except Exception:
            continue
        canonical = node.get("mainEntityOfPage") or f"{BASE}/articles/{path.stem}"
        clean_url = canonical.replace(".html", "")
        category = ""
        m = re.search(r'<meta property="article:section" content="([^"]+)"', text)
        if m:
            category = html.unescape(m.group(1))
        if not category:
            for item in node.get("@graph", []):
                pass
        out.append({
            "slug": path.stem,
            "title": html.unescape(node.get("headline") or path.stem),
            "description": html.unescape(node.get("description") or ""),
            "image": node.get("image") if isinstance(node.get("image"), str) else
                     (node.get("image") or [{}])[0].get("url", ""),
            "published_dt": dt,
            "modified_dt": _parse_dt(node.get("dateModified")) or dt,
            "url": clean_url,
            "category": category or "Artificial Intelligence",
        })
    out.sort(key=lambda a: a["published_dt"], reverse=True)
    return out


def _parse_dt(value):
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except Exception:
        return None


def escape(value):
    return html.escape(str(value), quote=True)


def strip_xml_trailing_ws(node):
    """Remove trailing spaces/tabs from ET text/tail nodes before writing."""
    if node.text:
        node.text = re.sub(r"[ \t]+(?=\n)", "", node.text)
    for child in node:
        if child.tail:
            child.tail = re.sub(r"[ \t]+(?=\n)", "", child.tail)
        strip_xml_trailing_ws(child)


def rebuild_news_sitemap(public: Path, articles):
    now = datetime.now(IST)
    start = now - timedelta(hours=NEWS_WINDOW_HOURS)
    fresh = [a for a in articles if start <= a["published_dt"] <= now + timedelta(hours=2)]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<urlset xmlns="{NS_S}" xmlns:news="{NS_N}" xmlns:image="{NS_I}">',
        f'  <!-- Generated {now.isoformat()} | rolling {NEWS_WINDOW_HOURS}h window | {len(fresh)} articles -->',
    ]
    for a in fresh:
        lines += [
            "  <url>",
            f"    <loc>{escape(a['url'])}</loc>",
            "    <news:news>",
            "      <news:publication>",
            "        <news:name>AINews</news:name>",
            "        <news:language>en</news:language>",
            "      </news:publication>",
            f"      <news:publication_date>{a['published_dt'].isoformat(timespec='seconds')}</news:publication_date>",
            f"      <news:title>{escape(a['title'])}</news:title>",
            "    </news:news>",
        ]
        if a["image"]:
            lines += [
                "    <image:image>",
                f"      <image:loc>{escape(a['image'])}</image:loc>",
                f"      <image:title>{escape(a['title'])}</image:title>",
                "    </image:image>",
            ]
        lines.append("  </url>")
    lines.append("</urlset>")
    (public / "news-sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(fresh)


STATIC_SITEMAP_URLS = (
    ("/", "2026-11-21T15:35:00+05:30", "hourly", "1.0"),
    ("/authors/paresh-padsala", "2026-11-21T15:48:00+05:30", "weekly", "0.8"),
    ("/about", "2026-11-21T15:40:00+05:30", "monthly", "0.7"),
    ("/ethics", "2026-11-21T15:40:00+05:30", "monthly", "0.7"),
    ("/contact", "2026-11-21T15:40:00+05:30", "monthly", "0.7"),
    ("/privacy", "2026-11-24T00:00:00+05:30", "monthly", "0.5"),
    ("/terms", "2026-11-24T00:00:00+05:30", "monthly", "0.5"),
    ("/disclaimer", "2026-11-27T08:00:00+00:00", "monthly", "0.5"),
)


def _parse_sitemap_root(path: Path):
    """Parse sitemap.xml even if a legacy publisher left stray news:* tags."""
    text = path.read_text(encoding="utf-8", errors="replace")
    try:
        return ET.fromstring(text)
    except ET.ParseError:
        cleaned = re.sub(r"<news:.*?</news:>", "", text, flags=re.S)
        cleaned = re.sub(r"<news:[^>]*/>", "", cleaned)
        try:
            return ET.fromstring(cleaned)
        except ET.ParseError:
            print("[sync_discovery] sitemap.xml unreadable; rebuilding static shell")
            root = ET.Element(f"{{{NS_S}}}urlset")
            for path_part, lastmod, freq, priority in STATIC_SITEMAP_URLS:
                url = ET.SubElement(root, f"{{{NS_S}}}url")
                ET.SubElement(url, f"{{{NS_S}}}loc").text = BASE + path_part
                ET.SubElement(url, f"{{{NS_S}}}lastmod").text = lastmod
                ET.SubElement(url, f"{{{NS_S}}}changefreq").text = freq
                ET.SubElement(url, f"{{{NS_S}}}priority").text = priority
            return root


def rebuild_sitemap(public: Path, articles):
    path = public / "sitemap.xml"
    root = _parse_sitemap_root(path)
    article_locs = set()
    for url in list(root):
        loc = _text(url.find(f"{{{NS_S}}}loc"))
        if "/articles/" in loc:
            article_locs.add(loc)
            root.remove(url)
    article_locs.update(a["url"] for a in articles)
    if articles:
        newest = max(a["modified_dt"] for a in articles)
        for url in list(root):
            if _text(url.find(f"{{{NS_S}}}loc")) == BASE + "/":
                lm = url.find(f"{{{NS_S}}}lastmod")
                if lm is not None:
                    lm.text = newest.isoformat(timespec="seconds")
                break
    for a in articles:
        url = ET.SubElement(root, f"{{{NS_S}}}url")
        ET.SubElement(url, f"{{{NS_S}}}loc").text = a["url"]
        ET.SubElement(url, f"{{{NS_S}}}lastmod").text = a["modified_dt"].isoformat()
        ET.SubElement(url, f"{{{NS_S}}}changefreq").text = "daily"
        ET.SubElement(url, f"{{{NS_S}}}priority").text = "0.9"
        if a["image"]:
            img = ET.SubElement(url, f"{{{NS_I}}}image")
            ET.SubElement(img, f"{{{NS_I}}}loc").text = a["image"]
            ET.SubElement(img, f"{{{NS_I}}}title").text = a["title"]
    # Drop duplicate locs while preserving order.
    seen = set()
    for url in list(root):
        loc = _text(url.find(f"{{{NS_S}}}loc"))
        if loc in seen:
            root.remove(url)
        else:
            seen.add(loc)
    strip_xml_trailing_ws(root)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)
    return len(article_locs)


def rebuild_rss(public: Path, articles):
    path = public / "rss.xml"
    tree = ET.parse(path)
    channel = tree.getroot().find("channel")
    # lastBuildDate tracks when the feed was actually rebuilt, not an old publish date.
    built = datetime.now(IST)
    last_build = channel.find("lastBuildDate")
    if last_build is None:
        last_build = ET.SubElement(channel, "lastBuildDate")
    last_build.text = format_datetime(built)
    for item in list(channel.findall("item")):
        channel.remove(item)
    for a in articles[:FEED_LIMIT]:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = a["title"]
        ET.SubElement(item, "link").text = a["url"]
        guid = ET.SubElement(item, "guid", isPermaLink="true")
        guid.text = a["url"]
        ET.SubElement(item, "pubDate").text = format_datetime(a["published_dt"])
        ET.SubElement(item, f"{{{NS_DC}}}creator").text = "Paresh Padsala (AINews)"
        ET.SubElement(item, "category").text = a["category"]
        ET.SubElement(item, "description").text = a["description"]
        if a["image"]:
            enclosure_len = 153600
            if a["image"].startswith(BASE + "/"):
                local_img = public / a["image"][len(BASE) + 1:]
                try:
                    enclosure_len = local_img.stat().st_size
                except OSError:
                    pass
            ET.SubElement(item, "enclosure", url=a["image"], type="image/jpeg", length=str(enclosure_len))
            ET.SubElement(item, f"{{{NS_MEDIA}}}content",
                          url=a["image"], medium="image", width="1376", height="768")
    strip_xml_trailing_ws(tree.getroot())
    tree.write(path, encoding="utf-8", xml_declaration=True)
    return min(len(articles), FEED_LIMIT)


def rebuild_api(public: Path, articles):
    path = public / "api" / "articles.json"
    items = [{
        "title": a["title"],
        "category": a["category"],
        "date": a["published_dt"].strftime("%B %d, %Y"),
        "url": a["url"].replace(BASE, ""),
        "excerpt": a["description"],
        "image": a["image"],
        "badge": "LATEST" if i < 3 else a["category"],
    } for i, a in enumerate(articles)]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(items)


def rebuild_llms(public: Path, articles):
    path = public / "llms.txt"
    text = path.read_text(encoding="utf-8")
    text = text.replace("News Sitemap: https://ainews.krishnavibez.in/sitemap.xml",
                        "Google News Sitemap: https://ainews.krishnavibez.in/news-sitemap.xml\n"
                        "- Full XML Sitemap: https://ainews.krishnavibez.in/sitemap.xml")
    heading = "## In-Depth Articles & Technical Benchmarks"
    if heading in text:
        head, tail = text.split(heading, 1)
        next_section = re.search(r"\n## ", tail)
        tail_after = tail[next_section.start():] if next_section else "\n"
        block = [heading.rstrip()]
        for a in articles[:10]:
            block.append(f"- [{a['title']}]({a['url']}): {a['description'][:180]}")
        text = head + "\n".join(block) + "\n" + tail_after.lstrip("\n")
    path.write_text(text, encoding="utf-8")

    full = public / "llms-full.txt"
    lines = ["# AINews — Complete Machine-Readable Article Archive", ""]
    for a in articles:
        lines += [f"## {a['title']}", f"URL: {a['url']}",
                  f"Published: {a['published_dt'].isoformat()}",
                  f"Category: {a['category']}", "", a["description"], ""]
    full.write_text("\n".join(lines), encoding="utf-8")


def ensure_robots(public: Path):
    path = public / "robots.txt"
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"(?m)^Sitemap: .*\n", "", text)
    text = text.rstrip() + "\n" + "\n".join(
        f"Sitemap: {BASE}/{name}" for name in
        ("sitemap.xml", "news-sitemap.xml", "rss.xml")) + "\n"
    path.write_text(text, encoding="utf-8")


def sync_all(public: Path | None = None, verbose: bool = True):
    public = public or Path(__file__).resolve().parent / "public"
    articles = collect_articles(public)
    counts = {
        "articles": len(articles),
        "news_48h": rebuild_news_sitemap(public, articles),
        "sitemap": rebuild_sitemap(public, articles),
        "rss": rebuild_rss(public, articles),
        "api": rebuild_api(public, articles),
    }
    rebuild_llms(public, articles)
    ensure_robots(public)
    if verbose:
        print("⚡ Discovery sync:", counts)
    return counts


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    sync_all(root / "public")

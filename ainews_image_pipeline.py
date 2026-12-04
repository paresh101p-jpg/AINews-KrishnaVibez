#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AINews image pipeline: fresh news -> prompts -> Flow -> verified catbox URLs -> summary -> cleanup.

Commands:
  fresh     fetch only unseen news, write prompt files, register pending images
  attach    attach JPEGs downloaded from Google Flow (no uploads yet)
  upload    upload attached images to Catbox and verify the returned URLs
  verify    re-check all stored URLs and mark dead ones invalid
  sync      rebuild world_ai_images_uploaded.json from verified manifest URLs only
  zip       collect all downloaded Flow JPEGs into one ZIP after 5 batches
  unzip     extract the verified ZIP back into the attach folder before upload
  prune     drop stale pending images from earlier aborted runs
  summary   write ainews_image_summary.md / .json with usage inventory
  cleanup   delete PC downloads, local temp JPEGs and ZIP after URLs are verified
  status    print compact JSON status
"""

import hashlib
import json
import os
import re
import shutil
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "ainews_image_manifest.json"
POOL = ROOT / "ai_editorial_pool.json"
NEWS = ROOT / "world_ai_news_50.json"
PROMPTS = ROOT / "flow_prompts_to_generate.json"
CURRENT = ROOT / "current_flow_prompts.json"
MD = ROOT / "GOOGLE_FLOW_PROMPTS.md"
UPLOADED = ROOT / "world_ai_images_uploaded.json"
STATE = ROOT / ".ainews_image_state.json"
SUMMARY_MD = ROOT / "ainews_image_summary.md"
SUMMARY_JSON = ROOT / "ainews_image_summary.json"
SCRATCH = Path(os.environ.get("AINEWS_SCRATCH") or r"E:\OpenCode")
TEMP_IMAGES = SCRATCH / "ainews-images"
DOWNLOADS = SCRATCH / "ainews-downloads"
ZIP_FILE = SCRATCH / "ainews_images_batch.zip"
PC_DOWNLOAD_DIRS = (
    DOWNLOADS,
    Path(r"C:\Users\Admin\AppData\Local\Temp\opencode"),  # legacy scratch, still cleaned
    Path.home() / "Downloads",
    Path.home() / "OneDrive" / "Desktop" / "aaaaaaaaaaaaaaaaaa",
)
HISTORY = ROOT / "ai_news_history.json"

SCENES = {
    "SILICON & GPUS": "semiconductor fabrication cleanroom, macro wafer and GPU interposer details",
    "FRONTIER LLMS": "abstract neural reasoning architecture, glowing token streams and reasoning graph",
    "ROBOTICS": "humanoid robot on a precision assembly line, detailed mechanical joints",
    "AI DATACENTERS": "hyperscale server halls, liquid cooling pipes and power infrastructure",
    "BIOTECH & AI HEALTH": "molecular biology laboratory, protein folding visualization, clinical research",
    "QUANTUM COMPUTING": "cryogenic quantum chandelier with superconducting qubit array",
    "AGENTS & CODING": "autonomous coding agents collaborating inside a modern IDE environment",
    "JOBS & CAREERS": "diverse technology workforce reskilling with AI tools in a bright office",
    "BUSINESS & FINANCE": "global AI capital markets, trading floor screens and investment flow",
    "WORLD & GEOPOLITICS": "world map with semiconductor supply routes and policy briefing room",
    "CYBERSECURITY & AI": "cyber defense operations center with threat visualization screens",
    "OPEN SOURCE": "open-source community servers and collaborative code visualization",
    "AUTONOMOUS VEHICLES": "robotaxi fleet navigating a smart city intersection",
    "MEDIA & GENERATIVE VIDEO": "virtual production studio with generative cinema light stages",
    "CLIMATE & ENERGY AI": "smart grid, solar arrays and battery storage under AI control",
    "EDUCATION & EDTECH AI": "personalized AI tutor with students in a modern classroom",
    "SPACE & SATELLITE AI": "orbital edge-AI satellites above the Earth",
}
DEFAULT_SCENE = "high-tech AI research facility, clean editorial documentary lighting"


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def empty_manifest():
    return {"version": 1, "updated_at": now_iso(), "news": {}, "images": {}, "runs": []}


def load_manifest():
    data = load_json(MANIFEST, None)
    if not isinstance(data, dict):
        return empty_manifest()
    data.setdefault("news", {})
    data.setdefault("images", {})
    data.setdefault("runs", [])
    return data


def norm_title(title):
    t = re.sub(r"\s+-\s+[^-]+$", "", str(title or ""))
    t = t.lower()
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(t.split())


def news_key(title, link=""):
    seed = norm_title(title) or str(link)
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:12]


def image_id(key, num):
    return f"ain_{key}_img{num}"


def seen_title_keys():
    keys = set()
    for news in load_manifest()["news"].values():
        keys.add(news.get("news_key"))
    for entry in load_json(HISTORY, []) or []:
        keys.add(news_key(entry.get("title", "")))
    for entry in load_json(NEWS, []) or []:
        keys.add(news_key(entry.get("title", ""), entry.get("link", "")))
    for entry in load_json(POOL, []) or []:
        if entry.get("news_title"):
            keys.add(news_key(entry["news_title"]))
    return keys


def fetch_fresh_news(limit=50):
    import ainews_image_scheduler as sched

    seen = seen_title_keys()
    rss_urls = [
        "https://news.google.com/rss/search?q=Artificial+Intelligence+jobs+economy+funding+when:3d&hl=en-US&gl=US&ceid=US:en",
        "https://news.google.com/rss/search?q=Nvidia+AI+chips+robotics+quantum+biotech+when:3d&hl=en-US&gl=US&ceid=US:en",
        "https://news.google.com/rss/search?q=AI+cybersecurity+geopolitics+healthcare+climate+when:3d&hl=en-US&gl=US&ceid=US:en",
        "https://news.google.com/rss/search?q=artificial+intelligence+when:2d&hl=en-US&gl=US&ceid=US:en",
        "https://news.google.com/rss/search?q=AI+model+launch+startup+funding+when:3d&hl=en-US&gl=US&ceid=US:en",
        "https://news.google.com/rss/search?q=AI+robot+datacenter+chip+when:3d&hl=en-US&gl=US&ceid=US:en",
        "https://news.google.com/rss/search?q=generative+AI+enterprise+research+when:3d&hl=en-US&gl=US&ceid=US:en",
    ]

    candidates = []
    for url in rss_urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                root = ET.fromstring(resp.read())
            for item in root.findall(".//item"):
                title_el = item.find("title")
                if title_el is None or not title_el.text:
                    continue
                title = title_el.text.split(" - ")[0].strip()
                key = news_key(title)
                if not title or key in seen:
                    continue
                seen.add(key)
                link_el = item.find("link")
                date_el = item.find("pubDate")
                candidates.append({
                    "title": title,
                    "category": sched.categorize_topic(title),
                    "link": (link_el.text or "").strip() if link_el is not None else "",
                    "published": (date_el.text or "").strip() if date_el is not None else "",
                    "source": "google_news_rss",
                    "news_key": key,
                })
        except Exception as exc:
            print(f"[fresh] RSS warning: {exc}", file=sys.stderr)

    # Pass 1: one story per category (strict unique coverage).
    picked = []
    used_categories = set()
    for cand in candidates:
        if cand["category"] in used_categories:
            continue
        used_categories.add(cand["category"])
        picked.append(cand)
        if len(picked) >= limit:
            break

    # Pass 2: fill the rest, max 5 per category.
    if len(picked) < limit:
        cat_counts = Counter(x["category"] for x in picked)
        picked_keys = {x["news_key"] for x in picked}
        for cand in candidates:
            if len(picked) >= limit:
                break
            if cand["news_key"] in picked_keys:
                continue
            if cat_counts[cand["category"]] >= 5:
                continue
            cat_counts[cand["category"]] += 1
            picked_keys.add(cand["news_key"])
            picked.append(cand)

    for i, item in enumerate(picked, 1):
        item["index"] = i
    return picked


def build_prompts(news_items):
    prompts = []
    for item in news_items:
        scene = SCENES.get(item["category"].upper(), DEFAULT_SCENE)
        title = item["title"]
        p1 = (
            f"Cinematic editorial photograph illustrating this AI news story: {title}. "
            f"Scene: {scene}. Original composition, hyper-realistic, natural photographic lighting, "
            f"16:9 widescreen, no text, no logos, no watermark, no copied source photo"
        )
        p2 = (
            f"Futuristic documentary wide shot visualizing this AI news story: {title}. "
            f"Scene: {scene}, atmospheric volumetric light, clean high-end editorial style, "
            f"16:9 widescreen, no text, no logos, no watermark, original artwork"
        )
        for n, prompt in enumerate((p1, p2), 1):
            prompts.append({
                "news_index": item["index"],
                "news_key": item["news_key"],
                "title": title,
                "category": item["category"],
                "link": item.get("link", ""),
                "image_num": n,
                "id": image_id(item["news_key"], n),
                "prompt": prompt,
            })
    return prompts


def cmd_fresh():
    manifest = load_manifest()
    carryover = []
    for key, news in manifest["news"].items():
        ids = news.get("image_ids", [])
        if not ids or news.get("source") == "curated_fallback":
            continue
        states = [manifest["images"].get(i, {}).get("status", "") for i in ids]
        used = [manifest["images"].get(i, {}).get("url_verified", False) for i in ids]
        if any(s == "active" for s in states) or any(used):
            continue
        carryover.append({
            "title": news["title"],
            "category": news["category"],
            "link": news.get("link", ""),
            "published": news.get("published", ""),
            "source": news.get("source", "google_news_rss"),
            "news_key": key,
        })
        if len(carryover) >= 50:
            break

    fresh = fetch_fresh_news(50 - len(carryover)) if len(carryover) < 50 else []
    news_items = carryover + fresh
    for i, item in enumerate(news_items, 1):
        item["index"] = i
    if not news_items:
        print(json.dumps({"new_news": 0, "new_images": 0, "message": "no unseen news; nothing changed"}))
        return 0

    prompts = build_prompts(news_items)

    news_file = []
    for item in news_items:
        news_file.append({
            "index": item["index"],
            "title": item["title"],
            "category": item["category"],
            "link": item["link"],
            "published": item["published"],
            "source": item["source"],
            "news_key": item["news_key"],
            "image_prompts": [p["prompt"] for p in prompts if p["news_key"] == item["news_key"]],
        })
    save_json(NEWS, news_file)
    save_json(PROMPTS, prompts)
    save_json(CURRENT, {"count": len(news_items), "total_images": len(prompts), "generated_at": now_iso(), "prompts": prompts})

    grouped = defaultdict(list)
    for p in prompts:
        grouped[p["category"]].append(p)
    lines = [
        "# Google Flow Prompts - AINews (fresh batch)",
        "",
        f"Generated: {now_iso()} | News: {len(news_items)} | Prompts: {len(prompts)}",
        r"Aspect ratio: 16:9 | Save each download as the exact `id` below + `.jpg` into `E:\OpenCode\ainews-images`.",
        "",
        "## Batches (20 prompts each)",
        "",
    ]
    for b in range(5):
        chunk = prompts[b * 20:(b + 1) * 20]
        if chunk:
            lines.append(f"- Batch {b + 1}: prompts {chunk[0]['news_index']}.{chunk[0]['image_num']} to {chunk[-1]['news_index']}.{chunk[-1]['image_num']} ({len(chunk)} images)")
    lines.append("")
    for cat, items in grouped.items():
        lines.append(f"## {cat} ({len(items)} images)")
        for p in items:
            lines.extend([
                "",
                f"### {p['id']} | news #{p['news_index']} | {p['title']}",
                f"Source: {p['link'] or 'curated fallback'}",
                "```",
                p["prompt"],
                "```",
            ])
    MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    save_json(STATE, {
        "last_run_timestamp": datetime.now().timestamp(),
        "last_run_date": now_iso(),
        "total_news": len(news_items),
        "total_images_to_generate": len(prompts),
        "status": "ready_for_flow",
        "images_generated": 0,
        "url_verified": 0,
    })

    pool = load_json(POOL, [])
    pool_by_id = {x.get("id"): x for x in pool if isinstance(x, dict)}
    for p in prompts:
        pid = p["id"]
        old = pool_by_id.get(pid)
        if old and old.get("url_verified") and old.get("url"):
            if pid in manifest["images"]:
                manifest["images"][pid].update({"url": old["url"], "status": "active", "url_verified": True})
            continue
        pool_by_id[pid] = {
            "id": pid,
            "url": "",
            "category": p["category"],
            "subtopic": norm_title(p["title"])[:80],
            "keywords": [w.lower() for w in re.findall(r"[a-z0-9_-]{3,}", p["title"].lower())][:12],
            "news_index": p["news_index"],
            "news_title": p["title"],
            "news_key": p["news_key"],
            "image_number": p["image_num"],
            "prompt": p["prompt"],
            "status": "pending_generation",
            "cdn_uploaded": False,
            "url_verified": False,
            "news_link": p["link"],
        }
        manifest["images"][pid] = {
            "id": pid,
            "news_key": p["news_key"],
            "title": p["title"],
            "category": p["category"],
            "prompt": p["prompt"],
            "url": "",
            "url_verified": False,
            "status": "pending_generation",
            "local_path": "",
            "created_at": now_iso(),
            "use_count": 0,
            "used_in_articles": [],
            "last_used_date": None,
        }

    # Drop only old fake world_ai_news entries that never had a verified URL.
    pool = [x for x in pool if not (
        str(x.get("id", "")).startswith("world_ai_news_")
        and not x.get("url_verified")
    )]
    seen_ids = set()
    clean_pool = []
    for x in pool:
        if x.get("id") in seen_ids:
            continue
        seen_ids.add(x.get("id"))
        clean_pool.append(x)
    for pid, entry in pool_by_id.items():
        if pid not in seen_ids:
            clean_pool.append(entry)
    save_json(POOL, clean_pool)

    for item in news_items:
        manifest["news"][item["news_key"]] = {
            "news_key": item["news_key"],
            "title": item["title"],
            "category": item["category"],
            "link": item["link"],
            "source": item["source"],
            "first_seen": now_iso(),
            "image_ids": [image_id(item["news_key"], 1), image_id(item["news_key"], 2)],
        }
    manifest["runs"].append({"timestamp": now_iso(), "action": "fresh", "new_news": len(news_items), "new_images": len(prompts), "urls_added": 0})
    manifest["updated_at"] = now_iso()
    save_json(MANIFEST, manifest)
    print(json.dumps({"new_news": len(news_items), "new_images": len(prompts), "prompt_file": str(PROMPTS.name), "md": str(MD.name)}))
    return 0


def cmd_attach():
    manifest = load_manifest()
    images = manifest["images"]
    by_id = {v.get("id"): k for k, v in images.items()}
    attached = 0
    invalid = []
    copied = 0
    TEMP_IMAGES.mkdir(parents=True, exist_ok=True)
    if DOWNLOADS.exists():
        for src in sorted(DOWNLOADS.glob("ain_*.jpg")):
            if src.stem not in by_id or src.stat().st_size < 5000:
                continue
            try:
                from PIL import Image, ImageStat
                with Image.open(src) as im:
                    if sum(ImageStat.Stat(im.convert("RGB")).stddev) / 3 < 10:
                        continue
                shutil.copy2(src, TEMP_IMAGES / src.name)
                copied += 1
            except Exception:
                continue
    if TEMP_IMAGES.exists():
        for path in sorted(TEMP_IMAGES.glob("*.jpg")):
            pid = path.stem
            if pid not in by_id:
                invalid.append(path.name)
                continue
            try:
                from PIL import Image
                with Image.open(path) as im:
                    im.verify()
                with Image.open(path) as im:
                    w, h = im.size
                ratio = w / h if h else 0
                if not (1.55 <= ratio <= 1.85):
                    invalid.append(f"{path.name} ratio={ratio:.2f}")
                    continue
            except Exception as exc:
                invalid.append(f"{path.name}: {exc}")
                continue
            images[by_id[pid]]["local_path"] = str(path)
            images[by_id[pid]]["status"] = "downloaded"
            attached += 1
    manifest["updated_at"] = now_iso()
    save_json(MANIFEST, manifest)
    print(json.dumps({"copied_from_flow": copied, "attached": attached, "invalid": invalid[:20], "invalid_count": len(invalid)}))
    return 0


def catbox_upload(path):
    import requests
    last_error = "catbox upload failed"
    for attempt in range(4):
        with open(path, "rb") as f:
            resp = requests.post(
                "https://catbox.moe/user/api.php",
                data={"reqtype": "fileupload"},
                files={"fileToUpload": (Path(path).name, f, "image/jpeg")},
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=90,
            )
        text = (resp.text or "").strip()
        if resp.status_code == 200 and text.startswith("https://files.catbox.moe/"):
            return text
        last_error = f"catbox {resp.status_code}: {text[:120]}"
        if attempt < 3:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(last_error)


def catbox_verify(url):
    import requests
    resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30, stream=True)
    ok = resp.status_code == 200 and "image" in (resp.headers.get("content-type") or "").lower()
    resp.close()
    return ok


def sync_pool_url(pid, url, verified):
    pool = load_json(POOL, [])
    changed = False
    for entry in pool:
        if entry.get("id") == pid:
            entry["url"] = url
            entry["status"] = "active" if verified else "pending_generation"
            entry["cdn_uploaded"] = bool(verified)
            entry["url_verified"] = bool(verified)
            if verified:
                entry["uploaded_at"] = now_iso()
            changed = True
            break
    if changed:
        save_json(POOL, pool)
    return changed


def cmd_upload():
    manifest = load_manifest()
    uploaded, failed = 0, []
    for pid, img in manifest["images"].items():
        if img.get("url_verified") or img.get("status") == "active":
            continue
        path = img.get("local_path")
        if not path or not os.path.exists(path):
            continue
        try:
            url = catbox_upload(path)
            if not catbox_verify(url):
                raise RuntimeError("verification failed")
        except Exception as exc:
            failed.append({"id": pid, "error": str(exc)[:160]})
            time.sleep(2)
            continue
        img["url"] = url
        img["url_verified"] = True
        img["status"] = "active"
        img["uploaded_at"] = now_iso()
        sync_pool_url(pid, url, True)
        uploaded += 1
        time.sleep(1.2)

    if uploaded:
        items = []
        for pid, img in manifest["images"].items():
            if img.get("url_verified") and img.get("url"):
                items.append({
                    "id": pid,
                    "catbox_url": img["url"],
                    "category": img["category"],
                    "news_index": img.get("news_index", 0),
                    "image_number": img.get("image_number", 0),
                    "url_verified": True,
                })
        tracking = {"timestamp": now_iso(), "total_uploaded": len(items), "items": items}
        save_json(UPLOADED, tracking)
        manifest["runs"].append({"timestamp": now_iso(), "action": "upload", "urls_added": uploaded})
        manifest["updated_at"] = now_iso()
        save_json(MANIFEST, manifest)
    print(json.dumps({"urls_added": uploaded, "failed": failed[:10], "failed_count": len(failed)}))
    return 0


def cmd_sync():
    """Rebuild the legacy tracking file from verified URLs only; drops stale fake URLs."""
    manifest = load_manifest()
    items = []
    for pid, img in manifest["images"].items():
        if not (img.get("url_verified") and str(img.get("url", "")).startswith("https://files.catbox.moe/")):
            continue
        items.append({
            "id": pid,
            "catbox_url": img["url"],
            "category": img.get("category", ""),
            "news_index": img.get("news_index", 0),
            "image_number": img.get("image_number", 0),
            "url_verified": True,
        })
    tracking = {"timestamp": now_iso(), "total_uploaded": len(items), "items": items}
    save_json(UPLOADED, tracking)
    print(json.dumps({"synced_urls": len(items), "file": UPLOADED.name}))
    return 0


def cmd_verify():
    manifest = load_manifest()
    ok, bad = 0, []
    for pid, img in manifest["images"].items():
        url = img.get("url")
        if not url:
            continue
        valid = catbox_verify(url)
        if valid:
            ok += 1
        else:
            img["url_verified"] = False
            img["status"] = "invalid"
            bad.append(pid)
            sync_pool_url(pid, "", False)
    manifest["updated_at"] = now_iso()
    save_json(MANIFEST, manifest)
    print(json.dumps({"verified": ok, "invalid_count": len(bad), "invalid": bad[:10]}))
    return 0


def mark_image_used(image_id_value, slug):
    manifest = load_manifest()
    img = manifest["images"].get(image_id_value)
    if not img:
        return False
    if slug not in img["used_in_articles"]:
        img["used_in_articles"].append(slug)
    img["use_count"] = len(img["used_in_articles"])
    img["last_used_date"] = now_iso()
    manifest["updated_at"] = now_iso()
    save_json(MANIFEST, manifest)
    return True


def pick_fresh_topic(category=None):
    """Pick an unseen story whose own verified images strictly match its category."""
    manifest = load_manifest()
    history_titles = {norm_title(x.get("title", "")) for x in load_json(HISTORY, []) or []}
    candidates = []
    for key, news in manifest["news"].items():
        if norm_title(news.get("title", "")) in history_titles:
            continue
        news_cat = str(news.get("category", "")).upper()
        if category and news_cat != str(category).upper():
            continue

        usable = []
        for image_id in news.get("image_ids", []):
            img = manifest["images"].get(image_id)
            if not img:
                continue
            url = str(img.get("url", ""))
            if not (img.get("url_verified") and url.startswith("https://files.catbox.moe/")):
                continue
            if str(img.get("category", "")).upper() != news_cat:
                continue
            usable.append((
                int(img.get("use_count", 0) or 0),
                str(img.get("last_used_date") or ""),
                image_id,
                img,
            ))
        if not usable:
            continue
        usable.sort(key=lambda x: (x[0], x[1], x[2]))
        candidates.append((news.get("last_picked_at", ""), key, news, usable))

    if not candidates:
        return None

    candidates.sort(key=lambda x: (x[0], x[1]))
    _, key, news, usable = candidates[0]
    manifest["news"][key]["last_picked_at"] = now_iso()
    manifest["updated_at"] = now_iso()
    save_json(MANIFEST, manifest)

    title = news["title"]
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:70].rstrip("-") or f"ainews-{key}"
    slug = re.sub(r"-\d{4}(-|$)", r"\1", slug)
    hero_id = usable[0][2]
    hero_img = usable[0][3]
    return {
        "slug": slug,
        "title": title,
        "category": news["category"],
        "meta_desc": (title[:157] + "...") if len(title) > 157 else title,
        "keywords": ", ".join(re.findall(r"[A-Za-z0-9]+", title.lower())[:10]),
        "read_time": "8 min read",
        "key_stats": "Verified AI news brief",
        "topic_summary": f"Fresh world AI news: {title}",
        "news_key": key,
        "image_ids": [item[2] for item in usable],
        "hero_image_id": hero_id,
        "hero_image": hero_img["url"],
    }


def inventory():
    manifest = load_manifest()
    images = list(manifest["images"].values())
    pool = load_json(POOL, []) or []
    pool_by_id = {x.get("id"): x for x in pool if isinstance(x, dict)}

    for img in images:
        pool_entry = pool_by_id.get(img["id"], {})
        used = pool_entry.get("used_in_articles", [])
        img["used_in_articles"] = sorted(set(list(img.get("used_in_articles", [])) + list(used)))
        img["use_count"] = len(img["used_in_articles"])

    total = len(images)
    active = [i for i in images if i.get("url_verified") and i.get("url")]
    pending = [i for i in images if not i.get("url_verified")]
    unused = [i for i in images if i.get("url_verified") and i.get("use_count", 0) == 0]
    usage = Counter(min(i.get("use_count", 0), 4) for i in images if i.get("url_verified"))
    recent_urls = sum(
        1 for r in manifest["runs"] if r.get("action") == "upload" and r.get("urls_added")
    )
    last_upload = [r for r in manifest["runs"] if r.get("action") == "upload"]
    new_urls = last_upload[-1].get("urls_added", 0) if last_upload else 0
    today = datetime.now(timezone.utc)
    uses_24h = 0
    for i in images:
        d = i.get("last_used_date")
        if not d:
            continue
        try:
            dt = datetime.fromisoformat(d.replace("Z", "+00:00"))
            if (today - dt).total_seconds() <= 86400:
                uses_24h += 1
        except Exception:
            pass
    daily_rate = 24  # परेश ने तय किया: daily 24 news publish हो रही हैं
    by_cat = Counter(i["category"] for i in active)
    return {
        "generated_at": now_iso(),
        "total_images": total,
        "verified_urls": len(active),
        "pending_or_invalid": len(pending),
        "unused_ready": len(unused),
        "used_once": usage.get(1, 0),
        "used_2x": usage.get(2, 0),
        "used_3x": usage.get(3, 0),
        "used_4x_plus": usage.get(4, 0),
        "new_urls_last_upload": new_urls,
        "usage_last_24h": uses_24h,
        "assumed_daily_rate": daily_rate,
        "days_of_images_left": round(len(unused) / daily_rate, 1),
        "recent_upload_runs": recent_urls,
        "by_category": dict(by_cat),
    }


def cmd_summary():
    data = inventory()
    save_json(SUMMARY_JSON, data)
    md = f"""# AINews Image Inventory ({data['generated_at'][:10]})

- Total images tracked: **{data['total_images']}**
- New URLs added (last upload): **{data['new_urls_last_upload']}**
- Verified catbox URLs: **{data['verified_urls']}**
- Pending / invalid: **{data['pending_or_invalid']}**
- Still unused (ready to pick): **{data['unused_ready']}**
- Used 1 time: **{data['used_once']}** | 2 times: **{data['used_2x']}** | 3 times: **{data['used_3x']}** | 4+ times: **{data['used_4x_plus']}**
- Usage in last 24h: **{data['usage_last_24h']}** (assumed daily rate {data['assumed_daily_rate']})
- Approx days of unused images left: **{data['days_of_images_left']} days**

Categories with verified URLs: {', '.join(f'{k}: {v}' for k, v in sorted(data['by_category'].items())) or 'none'}
"""
    SUMMARY_MD.write_text(md, encoding="utf-8")
    print(md)
    return 0


def cmd_zip():
    """Collect every downloaded Flow JPEG into one ZIP after the 5 batches."""
    manifest = load_manifest()
    valid_ids = set(manifest["images"].keys())
    included, skipped = [], []
    if ZIP_FILE.exists():
        ZIP_FILE.unlink()
    with zipfile.ZipFile(ZIP_FILE, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(TEMP_IMAGES.glob("*.jpg")):
            pid = path.stem
            if pid not in valid_ids or path.stat().st_size < 5000:
                skipped.append(path.name)
                continue
            zf.write(path, arcname=path.name)
            included.append(path.name)
    print(json.dumps({
        "zip_file": ZIP_FILE.name,
        "images_zipped": len(included),
        "skipped": skipped[:20],
        "skipped_count": len(skipped),
        "size_bytes": ZIP_FILE.stat().st_size if ZIP_FILE.exists() else 0,
    }))
    return 0


def cmd_unzip():
    """Extract the batch ZIP back into TEMP_IMAGES so upload uses the zipped originals."""
    manifest = load_manifest()
    images = manifest["images"]
    by_id = {v.get("id"): k for k, v in images.items()}
    if not ZIP_FILE.exists():
        print(json.dumps({"zip_missing": True, "zip_file": ZIP_FILE.name}))
        return 1

    TEMP_IMAGES.mkdir(parents=True, exist_ok=True)
    extracted, skipped = [], []
    with zipfile.ZipFile(ZIP_FILE) as zf:
        for name in zf.namelist():
            if Path(name).name != name or not name.lower().endswith(".jpg"):
                skipped.append(name)
                continue
            pid = Path(name).stem
            if pid not in by_id:
                skipped.append(name)
                continue
            target = TEMP_IMAGES / name
            with zf.open(name) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)
            try:
                from PIL import Image
                with Image.open(target) as im:
                    im.verify()
            except Exception as exc:
                target.unlink(missing_ok=True)
                skipped.append(f"{name}: {exc}")
                continue
            images[by_id[pid]]["local_path"] = str(target)
            images[by_id[pid]]["status"] = "downloaded"
            extracted.append(name)

    manifest["updated_at"] = now_iso()
    save_json(MANIFEST, manifest)
    print(json.dumps({
        "zip_file": ZIP_FILE.name,
        "extracted": len(extracted),
        "skipped": skipped[:20],
        "skipped_count": len(skipped),
    }))
    return 0 if extracted else 1


def cmd_prune():
    """Remove pending images/news left by aborted runs that are not in the current batch."""
    manifest = load_manifest()
    current_keys = set()
    for news in load_json(NEWS, []):
        key = news.get("news_key") or news.get("key")
        if key:
            current_keys.add(key)
    for item in load_json(PROMPTS, []):
        if item.get("news_key"):
            current_keys.add(item["news_key"])
    removed_images = []
    for image_id, img in list(manifest["images"].items()):
        if (not img.get("url_verified")
                and img.get("status") == "pending_generation"
                and img.get("news_key") not in current_keys):
            removed_images.append(image_id)
            del manifest["images"][image_id]
    removed_news = []
    for key, news in list(manifest["news"].items()):
        remaining = [i for i in news.get("image_ids", []) if i in manifest["images"]]
        if key not in current_keys and not remaining:
            removed_news.append(key)
            del manifest["news"][key]
        else:
            news["image_ids"] = remaining
    manifest["updated_at"] = now_iso()
    save_json(MANIFEST, manifest)
    print(json.dumps({
        "removed_pending_images": len(removed_images),
        "removed_news": len(removed_news),
        "remaining_images": len(manifest["images"]),
    }))
    return 0


def cmd_cleanup():
    """Delete only verified-run JPEGs from every known PC download folder, plus the ZIP."""
    manifest = load_manifest()
    verified_ids = {
        pid for pid, img in manifest["images"].items()
        if img.get("url_verified") and str(img.get("url", "")).startswith("https://files.catbox.moe/")
    }
    search_dirs = [TEMP_IMAGES, *PC_DOWNLOAD_DIRS]
    deleted_by_folder = Counter()
    checked = set()
    for pid in verified_ids:
        for base in search_dirs:
            target = base / f"{pid}.jpg"
            key = str(target)
            if key in checked:
                continue
            checked.add(key)
            if target.exists():
                try:
                    target.unlink()
                    deleted_by_folder[str(base)] += 1
                except OSError:
                    pass
        manifest["images"][pid]["local_path"] = ""

    zip_deleted = False
    if ZIP_FILE.exists():
        ZIP_FILE.unlink()
        zip_deleted = True

    manifest["updated_at"] = now_iso()
    save_json(MANIFEST, manifest)
    print(json.dumps({
        "deleted_verified_pc_images": sum(deleted_by_folder.values()),
        "deleted_by_folder": dict(deleted_by_folder),
        "deleted_zip": zip_deleted,
        "note": "Flow project deletion must be done by the agent via browser after URL verification",
    }))
    return 0


def cmd_status():
    print(json.dumps(inventory()))
    return 0


COMMANDS = {
    "fresh": cmd_fresh,
    "attach": cmd_attach,
    "upload": cmd_upload,
    "verify": cmd_verify,
    "sync": cmd_sync,
    "zip": cmd_zip,
    "unzip": cmd_unzip,
    "prune": cmd_prune,
    "summary": cmd_summary,
    "cleanup": cmd_cleanup,
    "status": cmd_status,
}

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd not in COMMANDS:
        print(__doc__)
        sys.exit(2)
    sys.exit(COMMANDS[cmd]())

"""Build the latest AINews inventory data table from verified local data only."""

from __future__ import annotations

import json
import re
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "ainews-data"
OUT_FILE = OUT_DIR / "latest_data_table.md"
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif")
DAILY_NEWS = 24  # परेश ने तय किया: daily 24 news publish हो रही हैं
IMAGES_PER_NEWS = (1, 2)


def load_json(name: str):
    path = ROOT / name
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def value_len(value) -> int:
    if isinstance(value, (list, dict, tuple, set)):
        return len(value)
    if isinstance(value, int):
        return value
    return 0


def git_tracked_images() -> int:
    try:
        files = subprocess.check_output(
            ["git", "ls-files"], cwd=ROOT, text=True, encoding="utf-8"
        ).splitlines()
    except Exception:
        return 0
    return sum(1 for name in files if name.lower().endswith(IMAGE_EXTS))


def fmt_pct(part: int, total: int) -> str:
    if not total:
        return "0%"
    return f"{part / total * 100:.1f}%"


def use_count(entry: dict) -> int:
    if isinstance(entry.get("use_count"), int):
        return int(entry["use_count"])
    return len(entry.get("used_in_articles") or [])


def build() -> str:
    summary = load_json("ainews_image_summary.json") or {}
    manifest = load_json("ainews_image_manifest.json") or {}
    uploaded = load_json("world_ai_images_uploaded.json") or {}
    pool = load_json("ai_editorial_pool.json") or []
    url_file = ROOT / "editorial_catbox_urls.txt"
    url_lines = len(url_file.read_text(encoding="utf-8", errors="replace").splitlines()) if url_file.exists() else 0

    catbox_pattern = re.compile(r"^https://files\.catbox\.moe/[A-Za-z0-9]{4,}\.[A-Za-z0-9]{2,5}$")
    pool_entries = pool if isinstance(pool, list) else []
    verified_pool = [
        e for e in pool_entries
        if isinstance(e, dict) and e.get("url_verified") and str(e.get("url") or "").startswith("http")
    ]
    pool_unverified = sum(
        1 for e in pool_entries
        if isinstance(e, dict) and catbox_pattern.match(str(e.get("url") or "")) and not e.get("url_verified")
    )
    pool_bad_catbox = sum(
        1 for e in pool_entries
        if isinstance(e, dict)
        and str(e.get("url") or "").startswith("http")
        and not str(e.get("url") or "").startswith("https://files.catbox.moe/")
    )
    bad_catbox_format = sum(
        1 for e in pool_entries
        if isinstance(e, dict)
        and str(e.get("url") or "").startswith("https://files.catbox.moe/")
        and not catbox_pattern.match(str(e.get("url") or ""))
    )
    pool_no_http = sum(
        1 for e in pool_entries
        if isinstance(e, dict) and not str(e.get("url") or "").startswith("http")
    )

    # Usage buckets are counted from verified pool entries only.
    usage = Counter(min(use_count(e), 4) for e in verified_pool)
    verified_unused = usage.get(0, 0)
    verified_used = len(verified_pool) - verified_unused

    manifest_images = list((manifest.get("images") or {}).values())
    manifest_verified = [i for i in manifest_images if i.get("url_verified") and i.get("url")]
    manifest_unused = sum(1 for i in manifest_verified if use_count(i) == 0)
    manifest_used = len(manifest_verified) - manifest_unused

    runs = manifest.get("runs") or []
    fresh_runs = [r for r in runs if r.get("action") == "fresh"]
    upload_runs = [r for r in runs if r.get("action") == "upload"]
    last_fresh = fresh_runs[-1] if fresh_runs else {}
    last_upload = upload_runs[-1] if upload_runs else {}

    news_count = value_len(manifest.get("news"))
    image_count = value_len(manifest.get("images"))
    total = int(summary.get("total_images") or image_count)
    verified_manifest = int(summary.get("verified_urls") or len(manifest_verified))

    generated_at = summary.get("generated_at", "unknown")
    if generated_at != "unknown":
        try:
            dt = datetime.fromisoformat(str(generated_at).replace("Z", "+00:00"))
            generated_at = dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        except Exception:
            pass

    by_category = Counter(
        str(e.get("category") or "UNCATEGORIZED").upper() for e in verified_pool
    )
    usage_24h = int(summary.get("usage_last_24h") or 0)

    lines = [
        "# AINews — आख़िरी डेटा टेबल",
        "",
        f"बनी: {generated_at}",
        "",
        "ये टेबल सिर्फ़ लोकल verify की गई फ़ाइलों से बनती है। कोई अनुमान या नकली संख्या नहीं।",
        "",
        "## आख़िरी रन",
        "",
        "| मेट्रिक | संख्या |",
        "|---|---:|",
        f"| आख़िरी fresh रन में बनीं images | {int(last_fresh.get('new_images') or 0)} |",
        f"| आख़िरी upload रन में नए URLs | {int(last_upload.get('urls_added') or 0)} |",
        f"| ताज़ा खबरें (manifest) | {news_count} |",
        f"| prompts/images (manifest) | {image_count} |",
        f"| verify Catbox URLs (manifest) | {verified_manifest} |",
        f"| pending / invalid | {summary.get('pending_or_invalid', 0)} |",
        f"| कुल generation/upload runs | {len(runs)} |",
        f"| editorial pool entries (कुल) | {len(pool_entries)} |",
        f"| बिना verify flag वाले Catbox URLs | {pool_unverified} |",
        f"| खराब/placeholder Catbox URLs | {pool_bad_catbox + bad_catbox_format} |",
        f"| बिना http URL वाली entries | {pool_no_http} |",
        f"| editorial_catbox_urls.txt लाइनें | {url_lines} |",
        f"| GitHub में track image फ़ाइलें | {git_tracked_images()} |",
        f"| world_ai_images_uploaded tracker | {value_len(uploaded.get('items'))} |",
        "",
        "## कुल इमेज स्टॉक (verify)",
        "",
        "| मेट्रिक | संख्या |",
        "|---|---:|",
        f"| कुल verify pool images | {len(verified_pool)} |",
        f"| इसमें fresh-news manifest images | {len(manifest_verified)} |",
        f"| अभी unused — पूरा verify pool | {verified_unused} |",
        f"| अभी unused — fresh-news rotation | {manifest_unused} |",
        f"| 1 बार इस्तेमाल | {usage.get(1, 0)} |",
        f"| 2 बार इस्तेमाल | {usage.get(2, 0)} |",
        f"| 3 बार इस्तेमाल | {usage.get(3, 0)} |",
        f"| 4+ बार इस्तेमाल | {usage.get(4, 0)} |",
        f"| कुल इस्तेमाल हुईं (verify) | {verified_used} |",
        "",
        f"## {DAILY_NEWS} न्यूज़/दिन के हिसाब से स्टॉक",
        "",
        "| हिसाब | बचा हुआ स्टॉक | दिन |",
        "|---|---:|---:|",
    ]
    for images_per_news in IMAGES_PER_NEWS:
        per_day = DAILY_NEWS * images_per_news
        lines.append(
            f"| पूरा verify pool, {images_per_news} image/न्यूज़ ({per_day}/दिन) | {verified_unused} | {verified_unused / per_day:.1f} दिन |"
        )
    for images_per_news in IMAGES_PER_NEWS:
        per_day = DAILY_NEWS * images_per_news
        lines.append(
            f"| सिर्फ़ fresh-news rotation, {images_per_news} image/न्यूज़ ({per_day}/दिन) | {manifest_unused} | {manifest_unused / per_day:.1f} दिन |"
        )
    lines.extend(
        [
            "",
            f"नोट: पिछले 24 घंटे में वास्तविक usage (summary) {usage_24h} है; ऊपर वाला हिसाब परेश के तय किए {DAILY_NEWS} न्यूज़/दिन पर आधारित है।",
            "",
            "## कैटेगरी वाइज़ verify URLs (पूरा pool)",
            "",
            "| कैटेगरी | URLs | हिस्सा |",
            "|---|---:|---:|",
        ]
    )
    for cat, count in sorted(by_category.items(), key=lambda kv: (-int(kv[1]), str(kv[0]))):
        count = int(count)
        lines.append(f"| {cat} | {count} | {fmt_pct(count, len(verified_pool))} |")
    lines.extend(
        [
            "",
            "## फ़ाइलें",
            "",
            "- स्रोत: `ainews_image_summary.json`, `ainews_image_manifest.json`, `world_ai_images_uploaded.json`, `ai_editorial_pool.json`",
            "- यह फ़ाइल हर `/AINews` रन के `summary` चरण के बाद दोबारा बनी है।",
            "- usage के आँकड़े सिर्फ़ `url_verified=true` वाली entries से गिने जाते हैं; dormant/खराब URLs शामिल नहीं।",
            "- GitHub पर असली image फ़ाइलें अलग हैं; Catbox URLs CDN पर रहते हैं और उनकी गिनती ऊपर अलग दिखाई गई है।",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(build(), encoding="utf-8")
    print(json.dumps({"file": OUT_FILE.relative_to(ROOT).as_posix(), "bytes": OUT_FILE.stat().st_size}, ensure_ascii=False))


if __name__ == "__main__":
    main()

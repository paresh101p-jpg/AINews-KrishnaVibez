"""Build the latest AINews inventory data table from verified local data only."""

from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "ainews-data"
OUT_FILE = OUT_DIR / "latest_data_table.md"
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif")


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


def build() -> str:
    summary = load_json("ainews_image_summary.json") or {}
    manifest = load_json("ainews_image_manifest.json") or {}
    uploaded = load_json("world_ai_images_uploaded.json") or {}
    pool = load_json("ai_editorial_pool.json") or []
    url_file = ROOT / "editorial_catbox_urls.txt"
    url_lines = len(url_file.read_text(encoding="utf-8", errors="replace").splitlines()) if url_file.exists() else 0

    catbox_pattern = re.compile(r"^https://files\.catbox\.moe/[A-Za-z0-9]{4,}\.[A-Za-z0-9]{2,5}$")
    pool_entries = pool if isinstance(pool, list) else []
    pool_verified = 0
    pool_unverified = 0
    pool_bad_catbox = 0
    pool_no_http = 0
    for entry in pool_entries:
        url = str(entry.get("url") or "")
        if not url.startswith("http"):
            pool_no_http += 1
        elif catbox_pattern.match(url):
            if entry.get("url_verified"):
                pool_verified += 1
            else:
                pool_unverified += 1
        else:
            pool_bad_catbox += 1

    total = int(summary.get("total_images") or 0)
    verified = int(summary.get("verified_urls") or 0)
    unused = int(summary.get("unused_ready") or 0)
    by_category = summary.get("by_category") or {}
    news_count = value_len(manifest.get("news"))
    image_count = value_len(manifest.get("images"))
    runs_count = value_len(manifest.get("runs"))

    generated_at = summary.get("generated_at", "unknown")
    if generated_at != "unknown":
        try:
            dt = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
            generated_at = dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        except Exception:
            pass

    lines = [
        "# AINews — आख़िरी डेटा टेबल",
        "",
        f"बनी: {generated_at}",
        "",
        "ये टेबल सिर्फ़ लोकल verify की गई फ़ाइलों से बनती है। कोई अनुमान या नकली संख्या नहीं।",
        "",
        "## रन स्नैपशॉट",
        "",
        "| मेट्रिक | संख्या |",
        "|---|---:|",
        f"| ताज़ा खबरें (manifest) | {news_count} |",
        f"| prompts/images (manifest) | {image_count} |",
        f"| कुल track की गई images | {total} |",
        f"| verify Catbox URLs | {verified} |",
        f"| pending / invalid | {summary.get('pending_or_invalid', 0)} |",
        f"| अभी unused (ready to pick) | {unused} |",
        f"| 1 बार इस्तेमाल | {summary.get('used_once', 0)} |",
        f"| 2 बार इस्तेमाल | {summary.get('used_2x', 0)} |",
        f"| 3 बार इस्तेमाल | {summary.get('used_3x', 0)} |",
        f"| 4+ बार इस्तेमाल | {summary.get('used_4x_plus', 0)} |",
        f"| पिछले upload में नए URLs | {summary.get('new_urls_last_upload', 0)} |",
        f"| पिछले 24 घंटे में usage | {summary.get('usage_last_24h', 0)} |",
        f"| अनुमानित बचा हुआ स्टॉक | {summary.get('days_of_images_left', 0)} दिन |",
        f"| कुल generation/upload runs | {runs_count} |",
        f"| editorial pool entries (कुल) | {len(pool_entries)} |",
        f"| उपयोगी verify pool images | {pool_verified} |",
        f"| बिना verify flag वाले Catbox URLs | {pool_unverified} |",
        f"| खराब/placeholder Catbox URLs | {pool_bad_catbox} |",
        f"| बिना http URL वाली entries | {pool_no_http} |",
        f"| editorial_catbox_urls.txt लाइनें | {url_lines} |",
        f"| GitHub में track image फ़ाइलें | {git_tracked_images()} |",
        f"| world_ai_images_uploaded tracker | {value_len(uploaded.get('items'))} |",
        "",
        "## कैटेगरी वाइज़ verify URLs",
        "",
        "| कैटेगरी | URLs | हिस्सा |",
        "|---|---:|---:|",
    ]
    for cat, count in sorted(by_category.items(), key=lambda kv: (-int(kv[1]), str(kv[0]))):
        count = int(count)
        lines.append(f"| {cat} | {count} | {fmt_pct(count, verified or total)} |")
    lines.extend(
        [
            "",
            "## फ़ाइलें",
            "",
            "- स्रोत: `ainews_image_summary.json`, `ainews_image_manifest.json`, `world_ai_images_uploaded.json`, `ai_editorial_pool.json`",
            "- ये फ़ाइल हर `/AINews` रन के `summary` चरण के बाद दोबारा बनी है।",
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

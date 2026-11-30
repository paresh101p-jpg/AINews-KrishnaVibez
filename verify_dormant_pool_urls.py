"""HTTP-verify dormant Catbox pool URLs and activate only the genuinely live ones."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
POOL = ROOT / "ai_editorial_pool.json"
CATBOX_RE = re.compile(r"^https://files\.catbox\.moe/[A-Za-z0-9]{4,}\.[A-Za-z0-9]{2,5}$")
HEADERS = {"User-Agent": "Mozilla/5.0 (AINews free-url verifier)"}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def is_image_magic(chunk: bytes) -> bool:
    return (
        chunk.startswith(b"\xff\xd8\xff")
        or chunk.startswith(b"\x89PNG\r\n\x1a\n")
        or (chunk[:4] == b"RIFF" and chunk[8:12] == b"WEBP")
    )


def verify_url(url: str) -> tuple[bool, str]:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20, stream=True)
        status = resp.status_code
        content_type = (resp.headers.get("content-type") or "").lower()
        length = int(resp.headers.get("content-length") or 0)
        chunk = next(resp.iter_content(32), b"")
        resp.close()
        if status != 200:
            return False, f"http_{status}"
        if "image" not in content_type:
            return False, "not_image_content_type"
        if length and length < 10000:
            return False, "too_small"
        if not is_image_magic(chunk):
            return False, "bad_image_magic"
        return True, "ok"
    except Exception as exc:
        return False, type(exc).__name__[:40]


def main() -> None:
    pool = json.loads(POOL.read_text(encoding="utf-8"))
    url_to_indices: dict[str, list[int]] = defaultdict(list)
    for idx, entry in enumerate(pool):
        url = str(entry.get("url") or "")
        if entry.get("url_verified") or not CATBOX_RE.match(url):
            continue
        url_to_indices[url].append(idx)

    results: dict[str, tuple[bool, str]] = {}
    checked = 0
    with ThreadPoolExecutor(max_workers=12) as executor:
        futures = {executor.submit(verify_url, url): url for url in url_to_indices}
        for future in as_completed(futures):
            url = futures[future]
            results[url] = future.result()
            checked += 1
            if checked % 50 == 0:
                print(f"checked {checked}/{len(url_to_indices)} unique URLs", flush=True)

    stamp = now_iso()
    live_entries = dead_entries = 0
    dead_samples: list[dict] = []
    for url, indices in url_to_indices.items():
        ok, reason = results.get(url, (False, "not_checked"))
        for idx in indices:
            entry = pool[idx]
            entry["verification_checked_at"] = stamp
            if ok:
                entry["url_verified"] = True
                entry["verified_at"] = stamp
                entry["verification_ok"] = True
                entry["status"] = "active"
                entry["cdn_uploaded"] = True
                live_entries += 1
            else:
                entry["url_verified"] = False
                entry["verification_ok"] = False
                dead_entries += 1
                if len(dead_samples) < 20:
                    dead_samples.append({"id": entry.get("id"), "url": url, "reason": reason})

    POOL.write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")
    total_verified = sum(1 for entry in pool if entry.get("url_verified"))
    print(json.dumps({
        "checked_entries": live_entries + dead_entries,
        "unique_urls_checked": len(url_to_indices),
        "activated_entries": live_entries,
        "dead_entries": dead_entries,
        "dead_samples": dead_samples,
        "pool_verified_total": total_verified,
        "pool_total": len(pool),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

"""Rescue bad/placeholder pool entries by downloading, PIL-checking and re-uploading real images."""

from __future__ import annotations

import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import requests
from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parent
POOL = ROOT / "ai_editorial_pool.json"
SCRATCH = Path(r"E:\OpenCode\ainews-rescue")
GOOD_CATBOX = re.compile(r"^https://files\.catbox\.moe/[A-Za-z0-9]{4,}\.[A-Za-z0-9]{2,5}$")
HEADERS = {"User-Agent": "Mozilla/5.0 (AINews free rescue verifier)"}
LOCAL_ROOTS = [
    ROOT / "public" / "images",
    ROOT / "public" / "images" / "generated",
    ROOT / "repaired_images",
    Path(r"E:\OpenCode\ainews-images"),
    Path(r"E:\OpenCode"),
    Path(r"C:\Users\Admin\AppData\Local\Temp\opencode"),
]
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def valid_image_bytes(data: bytes) -> bool:
    if len(data) < 8000 or len(data) > 30_000_000:
        return False
    try:
        with Image.open(io.BytesIO(data)) as im:
            im.load()
            spread = sum(ImageStat.Stat(im.convert("RGB")).stddev) / 3
        return spread >= 5
    except Exception:
        return False


def fetch_image(url: str):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=30, stream=True)
        if resp.status_code != 200:
            resp.close()
            return None, f"http_{resp.status_code}"
        ctype = (resp.headers.get("content-type") or "").lower()
        if "image" not in ctype:
            resp.close()
            return None, "not_image_content_type"
        chunks = []
        size = 0
        for chunk in resp.iter_content(65536):
            chunks.append(chunk)
            size += len(chunk)
            if size > 30_000_000:
                break
        resp.close()
        data = b"".join(chunks)
        if not valid_image_bytes(data):
            return None, "bad_or_blank_image"
        return data, "ok"
    except Exception as exc:
        return None, type(exc).__name__[:40]


def find_local(entry: dict) -> Path | None:
    names = {str(entry.get("id") or "")}
    url = str(entry.get("url") or "")
    if url:
        names.add(Path(url).name)
        names.add(Path(url).stem)
    names.discard("")
    for root in LOCAL_ROOTS:
        if not root.exists():
            continue
        for file in root.rglob("*"):
            if not file.is_file() or file.suffix.lower() not in IMAGE_EXTS:
                continue
            if file.stem in names or file.name in names:
                try:
                    if file.stat().st_size >= 8000 and valid_image_bytes(file.read_bytes()):
                        return file
                except Exception:
                    continue
    return None


def catbox_upload_bytes(data: bytes, name: str) -> str:
    resp = requests.post(
        "https://catbox.moe/user/api.php",
        data={"reqtype": "fileupload"},
        files={"fileToUpload": (name, data, "image/jpeg")},
        headers=HEADERS,
        timeout=90,
    )
    url = (resp.text or "").strip()
    if resp.status_code != 200 or not url.startswith("https://files.catbox.moe/"):
        raise RuntimeError(f"catbox {resp.status_code}: {url[:100]}")
    check, reason = fetch_image(url)
    if check is None:
        raise RuntimeError(f"uploaded URL failed verify: {reason}")
    return url


def main() -> None:
    SCRATCH.mkdir(parents=True, exist_ok=True)
    pool = json.loads(POOL.read_text(encoding="utf-8"))
    candidates = []
    for idx, entry in enumerate(pool):
        if entry.get("url_verified"):
            continue
        url = str(entry.get("url") or "")
        if url.startswith("https://files.catbox.moe/") and not GOOD_CATBOX.match(url):
            candidates.append((idx, entry, "bad_catbox"))
        elif url.startswith("http") and not url.startswith("https://files.catbox.moe/"):
            candidates.append((idx, entry, "site_url"))
        elif not url.startswith("http"):
            candidates.append((idx, entry, "empty"))

    stamp = now_iso()
    recovered = failed = 0
    url_cache: dict[str, str] = {}
    path_cache: dict[str, str] = {}
    samples: list[dict] = []

    for idx, entry, kind in candidates:
        original_url = str(entry.get("url") or "")
        new_url = ""
        source = ""
        reason = ""
        try:
            if kind in {"bad_catbox", "site_url"} and original_url in url_cache:
                new_url = url_cache[original_url]
                source = "cached_remote"
            elif kind in {"bad_catbox", "site_url"}:
                data, reason = fetch_image(original_url)
                if data is not None:
                    local = SCRATCH / f"{entry.get('id', 'rescue')}.jpg"
                    local.write_bytes(data)
                    if kind == "bad_catbox":
                        new_url = original_url
                        source = "descriptive_catbox_url_was_valid"
                    else:
                        new_url = catbox_upload_bytes(data, local.name)
                        source = "site_image_uploaded_to_catbox"
                    url_cache[original_url] = new_url
                else:
                    local = find_local(entry)
                    if local:
                        new_url = catbox_upload_bytes(local.read_bytes(), f"{entry.get('id', 'rescue')}.jpg")
                        source = f"local_recovery:{local.relative_to(ROOT) if ROOT in local.parents else local}"
            else:
                local = find_local(entry)
                if local:
                    key = str(local)
                    if key in path_cache:
                        new_url = path_cache[key]
                        source = "cached_local"
                    else:
                        new_url = catbox_upload_bytes(local.read_bytes(), f"{entry.get('id', 'rescue')}.jpg")
                        path_cache[key] = new_url
                        source = f"local_recovery:{local.relative_to(ROOT) if ROOT in local.parents else local}"
                else:
                    reason = "no_local_file"

            if new_url and GOOD_CATBOX.match(new_url):
                entry["url"] = new_url
                entry["url_verified"] = True
                entry["verification_ok"] = True
                entry["verified_at"] = stamp
                entry["verification_checked_at"] = stamp
                entry["status"] = "active"
                entry["cdn_uploaded"] = True
                entry["rescue_source"] = source
                recovered += 1
            else:
                failed += 1
                entry["url_verified"] = False
                entry["verification_ok"] = False
                entry["verification_checked_at"] = stamp
                if len(samples) < 25:
                    samples.append({"id": entry.get("id"), "kind": kind, "reason": reason or "unusable"})
        except Exception as exc:
            failed += 1
            entry["url_verified"] = False
            entry["verification_ok"] = False
            entry["verification_checked_at"] = stamp
            if len(samples) < 25:
                samples.append({"id": entry.get("id"), "kind": kind, "reason": type(exc).__name__[:40]})

    POOL.write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")
    total_verified = sum(1 for e in pool if e.get("url_verified"))
    print(json.dumps({
        "candidates": len(candidates),
        "by_kind": {k: sum(1 for _, _, kind in candidates if kind == k) for k in ["bad_catbox", "site_url", "empty"]},
        "recovered": recovered,
        "failed": failed,
        "failed_samples": samples,
        "pool_verified_total": total_verified,
        "pool_total": len(pool),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Submit only NEW sitemap URLs to Google Indexing API.
Tracks previously submitted URLs in scripts/submitted-urls.json so
only actually-new URLs are submitted (saves daily quota).
Free tier: ~200 URLs/day per project (no cost).
"""
import json
import os
import re
import sys
import urllib.request
import urllib.error

SITEMAP_PATH = "public/sitemap.xml"
SUBMITTED_FILE = "scripts/submitted-urls.json"
HOST = "ainews.krishnavibez.in"


def load_submitted_urls():
    if os.path.exists(SUBMITTED_FILE):
        try:
            with open(SUBMITTED_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return set(data.get("urls", []))
        except Exception:
            return set()
    return set()


def save_submitted_urls(urls):
    os.makedirs(os.path.dirname(SUBMITTED_FILE), exist_ok=True)
    with open(SUBMITTED_FILE, "w", encoding="utf-8") as f:
        json.dump(
            {
                "urls": sorted(urls),
                "last_updated": __import__("datetime").datetime.now().isoformat(),
            },
            f,
            indent=2,
        )


def get_sitemap_urls():
    if not os.path.exists(SITEMAP_PATH):
        print(f"Sitemap not found: {SITEMAP_PATH}")
        return []
    with open(SITEMAP_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    urls = re.findall(r"<loc>(https?://[^<]+)</loc>", content)
    return urls


def submit_to_google_indexing(urls, sa_json):
    """Submit URLs to Google Indexing API using service account."""
    import tempfile

    # Write service account key to temp file
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False
    ) as tmp:
        tmp.write(sa_json)
        tmp_path = tmp.name

    try:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build

        credentials = service_account.Credentials.from_service_account_file(
            tmp_path,
            scopes=["https://www.googleapis.com/auth/indexing"],
        )
        service = build("indexing", "v3", credentials=credentials)

        submitted_list = []
        failed = 0
        for url in urls:
            try:
                request = (
                    service.urlNotifications()
                    .publish(
                        body={"url": url, "type": "URL_UPDATED"}
                    )
                )
                request.execute()
                print(f"Google: submitted {url}")
                submitted_list.append(url)
            except Exception as e:
                print(f"Google: failed for {url}: {e}")
                failed += 1
        return submitted_list, failed
    except ImportError:
        print("google-api-python-client not installed, skipping Google Indexing API")
        return [], len(urls)
    finally:
        os.unlink(tmp_path)


def main():
    sa_json = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON")
    if not sa_json:
        print("GOOGLE_SERVICE_ACCOUNT_JSON not set — skipping Google Indexing API submission.")
        sys.exit(0)

    current_urls = get_sitemap_urls()
    submitted_urls = load_submitted_urls()

    new_urls = [u for u in current_urls if u not in submitted_urls]

    print(f"Sitemap has {len(current_urls)} URLs, {len(new_urls)} are new.")

    if not new_urls:
        print("No new URLs to submit.")
        sys.exit(0)

    submitted_list, failed = submit_to_google_indexing(new_urls, sa_json)

    # Update tracking file only with URLs that actually succeeded
    all_submitted = submitted_urls | set(submitted_list)
    save_submitted_urls(all_submitted)

    print(f"Done: {len(submitted_list)} submitted, {failed} failed. Total tracked: {len(all_submitted)}.")


if __name__ == "__main__":
    main()

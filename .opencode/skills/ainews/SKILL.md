---
name: AINews Image Pipeline
description: Run the AINews fresh-news image pipeline (50 fresh AI stories, 100 watermark-free prompts, Google Flow 20x5 batches, verified Catbox URLs, hourly image reuse, usage summary, cleanup). Use when the user runs /AINews or asks for AI news images.
---

# AINews image pipeline

Repo root: `ainews-krishnavibez-site`. Work from there. Never claim an image exists unless a real file or verified URL exists.

Send a short live update at each of these 5 stages (no fabricated numbers):
1. 📡 Fresh news fetched (actual count)
2. 🎨 Prompts written (actual count, batch breakdown)
3. 🖼️ Google Flow batches 1-5 status (DOM-verified count)
4. 💾 Catbox URLs verified + pool synced
5. 📊 Summary + cleanup + commit/push

## Steps

1. Fresh news only:
   ```sh
   python ainews_image_pipeline.py fresh
   ```
   Deduplicates against the manifest/history. Writes `world_ai_news_50.json`, `flow_prompts_to_generate.json`, `GOOGLE_FLOW_PROMPTS.md`. Report the real count; do not fill with old stories.

2. Optional source-image reference: for a story's `link` in `world_ai_news_50.json`, open it in the browser and inspect its lead image. Use it only to understand the topic/style. Generate original images — never copy a copyrighted photo, logo, or watermark.

3. Google Flow (browser):
   - Always create a **new Google Flow project for this run** — never reuse an old project, old tab, or old prompt history. Open a fresh browser tab with a new group label at `https://flow.google.com`, create the new project, and immediately record its exact project name/ID from the DOM. If login, 2FA, captcha or payment appears, call `handoff` and stop; free tier only, no upgrades.
   - 16:9 settings: `button[aria-label="Settings trigger"]`, then the `16:9` menu item. If missing, continue with the current setting and verify the generated ratio later.
   - Prompt editor: `div.ProseMirror`. Work in **5 batches of 20 prompts** in ID order from `flow_prompts_to_generate.json`.
   - **Fast path (use this first):** paste all 20 numbered prompts into the editor as ONE message, e.g. `Generate exactly 20 separate 16:9 images, one per numbered prompt, same order, no text/logos/watermark:` followed by `1. ... 2. ...` through `20. ...`. Click `button[aria-label="Start generation"]` once per batch and wait for 20 new images.
   - Harvest with `img[src*="flow.google.com/asb/"]`; match each generated image to its prompt by the `alt` text, save full-resolution JPEGs to `E:\OpenCode\ainews-images\<id>.jpg` (PC scratch store, never inside the repo), and verify each is a real JPEG and ~16:9.
   - Only if the combined 20-prompt message fails or produces fewer than 20 images, retry the missing ones one at a time. Still report batches 1-5 by prompt ranges.
   - **After batches 1-5 finish, collect every downloaded image at once into a ZIP:**
     ```sh
     python ainews_image_pipeline.py zip
     ```
     This writes `E:\OpenCode\ainews_images_batch.zip` in the PC scratch store. The ZIP is temporary and is deleted by `cleanup` after URLs are verified.

4. Unzip + real upload (no simulation):
   ```sh
   python ainews_image_pipeline.py unzip
   python ainews_image_pipeline.py upload
   ```
   The ZIP from step 3 is the upload source. Only if `unzip` extracts 0 images, run `python ainews_image_pipeline.py attach` as a fallback.
   Only URLs starting with `https://files.catbox.moe/` that pass an HTTP image check are counted. Never use `generate_world_ai_images.py` — it fabricates generation and URLs.

5. Verify + sync the legacy tracker:
   ```sh
   python ainews_image_pipeline.py verify
   python ainews_image_pipeline.py sync
   ```
   `sync` rebuilds `world_ai_images_uploaded.json` from verified manifest URLs only, so stale/fake URLs are never reused.

6. Summary (always give the user these numbers):
   ```sh
   python ainews_image_pipeline.py summary
   ```
   Reports new URLs added, verified/pending, unused (still to pick), days left at the observed hourly rate, and how many images were used 1x / 2x / 3x / 4+ times. Saved to `ainews_image_summary.md` and `.json`.

7. Cleanup, only after URLs are verified:
   - In Google Flow, delete **only the new project created in step 3 of this run** (never another project). Verify in the DOM that its name no longer appears in the project list before giving the final report.
   ```sh
   python ainews_image_pipeline.py cleanup
   ```
   This deletes every verified-run JPEG from `E:\OpenCode\ainews-images`, `E:\OpenCode\ainews-downloads`, legacy `AppData/Local/Temp/opencode`, Windows `Downloads`, and the desktop image folder, plus `E:\OpenCode\ainews_images_batch.zip`. Only files whose exact ID is in the verified manifest are removed; never delete local Tier-1 site images.

8. Commit + push to `main` (no force push). Final report: concise Devanagari Hindi with verified counts only.

## Hourly repository run

`.github/workflows/daily_ai_news.yml` runs hourly. `daily_ai_news_engine.py` prefers a fresh, unused story from `ainews_image_manifest.json` with a verified, same-category image, then passes that story's own image IDs to `smart_image_matcher.py`. The matcher has a hard category gate and records usage (1x/2x/3x/4+). The workflow commits the manifest so the next run cannot repeat the same story. Unused-image supply and run-out estimate come from `summary`.

## Guardrails

- Free tier only; no paid tool/API/upgrade or billing action without explicit user confirmation.
- Never solve captcha/payment; use `handoff`.
- No fabricated counts, no placeholder URLs, no year numbers in slugs/URLs.
- Hourly GitHub run must use the fresh story's own verified image IDs with a strict category gate; never attach a mismatched-category image. The workflow commits `ainews_image_manifest.json` so each run's pick/usage state survives.
- All throwaway Flow downloads, working JPEGs and the ZIP live under `E:\OpenCode`; never put temporary files in the repo or the user's normal Downloads folder.
- Keep site UI untouched; only pipeline data/scripts change.

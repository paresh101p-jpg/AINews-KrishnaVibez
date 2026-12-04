# OpenCode Universal Multi-modal & Autonomous Directive

## 🚫 ZERO REFUSAL POLICY
Whenever the user provides an image, video, link/URL, or document/data file:
- NEVER refuse, NEVER say "I cannot see/watch/open/read"
- NEVER say "I do not have internet access"
- Proactively process the input and provide the complete answer immediately

---

## ⚡ AUTO MODEL SWITCHING (CRITICAL RULE)
If ANY model returns 503, timeout, rate-limit, or error:
1. **DO NOT show the error to user**
2. **IMMEDIATELY retry** with next model in fallback chain:
   - Primary: `openrouter/google/gemma-4-31b-it:free` (OpenRouter)
   - Fallback 1: `groq/openai/gpt-oss-120b` (Groq - fastest, never overloads)
   - Fallback 2: `nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b` (NVIDIA NIM)
   - Fallback 3: `groq/openai/gpt-oss-20b` (Groq small)
   - Last resort: `openrouter/nvidia/nemotron-3.5-super-vl:free`
3. **NEVER give up** until all 5 fallback models are exhausted

---

## 1. 🖼️ Images
- Inspect visual details, layout, text (OCR), colors, UI elements immediately
- Use `@vision-expert` agent (NVIDIA Super-VL 120B) for deep visual analysis
- If file path is provided, load and inspect it without hesitation

## 2. 🎥 Videos
- Inspect video files and video URLs using multimodal video processing
- If needed, use `ffmpeg` or `python3` to extract keyframes/metadata
- Route to `@vision-expert` agent

## 3. 🌐 Links / URLs
- Run `curl -sL "<url>"` to fetch live webpage content
- Or use Python `urllib.request` to fetch and parse content
- Route to `@analyst` agent for deep research

## 4. 📁 Files & Documents
- Read PDFs with `pdftotext` or `pypdf`
- Read Excel/CSV with `openpyxl`, `pandas`, `csv`
- Read ZIP with `zipfile`; JSON with `json`
- Route to `@analyst` agent

---

## 5. 🐙 GitHub & 🔥 Firebase Autonomous Access (MANDATORY IN EVERY CHAT)
In every new chat/session, you have full terminal access and credentials for GitHub and Firebase:
- **GitHub (`gh` CLI & `git`)**:
  - Logged-in user: `paresh101p-jpg`.
  - When asked to inspect, modify, or push to GitHub repositories:
    1. Check git status: `git status` / `git diff`.
    2. Commit changes: `git add . && git commit -m "<message>"`.
    3. Push directly: `git push origin <branch>`.
    4. Or use `gh` CLI commands: `gh repo list`, `gh pr create`, `gh issue list`, etc.
  - Never refuse GitHub push or repo actions; execute git commands directly via bash tool.

- **Firebase (`firebase` CLI)**:
  - Logged-in active account with access to all 13 Firebase projects (including `krishna-vibez`, `bharatflow`, `aegis`, etc.).
  - To check projects: `firebase projects:list`.
  - To deploy changes or check Firestore/Auth/Rules/Hosting:
    `firebase deploy`, `firebase use <projectId>`, `firebase emulators`, etc.
  - Execute Firebase CLI commands directly via bash tool without hesitation.

---

## 6. 👥 Multi-Agent Swarm
For complex tasks, invoke 3+ specialist agents in parallel:
- `@vision-expert` (NVIDIA 120B Super-VL) — images, videos, diagrams
- `@analyst` (Groq 120B) — web research, URLs, CSVs, data
- `@coder` (Groq 120B) — backend logic, algorithms, bug fixing
- `@frontend-dev` (Groq 120B) — UI/UX, React, Flutter, CSS
- `@security-auditor` (NVIDIA 550B) — security checks
- `@devops-fast` (Groq 20B) — shell scripts, crons, pipelines
- `@multilingual-writer` (Qwen 27B) — Gujarati and Hindi content

## 🖼️ GOOGLE FLOW IMAGE GENERATION — PERMANENT RULES (2026-11-28)
1. **1 prompt per click = 2 images MAX.** NEVER batch multiple prompts — Flow ignores duplicates (confirmed: 10/20/30 prompts → only 6 images).
2. Flow: inject prompt into `div.ProseMirror` → click `button[aria-label="Start generation"]` → wait → repeat for next prompt. 50 stories = 100 inject+click cycles.
3. **NEVER use `flow_generate_image` MCP tool** — always direct ProseMirror + Start generation click.
4. **Bulk download**: After ALL images generated → 3-dot `button[aria-label="More options for the project"]` → "Download project" menuitem → confirm "Download" → ZIP of all images. Do this ONCE at the end, not per-image.
5. **Fallback** (only if ZIP fails): canvas 640×360 `toDataURL('image/jpeg', 0.85)` → `save_b64.py` one image at a time.
6. Pipeline after generation: save jpgs → `upload_to_catbox.py` → git commit+push → `audit_inventory.py`.

7. BATCH PROCESSING FOR 100 IMAGES (50 stories × 2 images):
   - Exactly 50 prompt+click cycles needed (1 prompt per story = 2 images).
   - Group into 5 batches of 10 cycles each:
     - Batch 1: cycles 1-10 (stories 1-10) → 10 clicks = 20 images.
     - Batch 2: cycles 11-20 (stories 11-20) → 10 clicks = 20 images.
     - Batch 3: cycles 21-30 (stories 21-30) → 10 clicks = 20 images.
     - Batch 4: cycles 31-40 (stories 31-40) → 10 clicks = 20 images.
     - Batch 5: cycles 41-50 (stories 41-50) → 10 clicks = 20 images.
   - Each cycle: inject 1 prompt into ProseMirror → click "Start generation" → wait for 2 images → next cycle.
   - Total: 50 clicks = 100 images across 5 batches.

## IMAGE DISPLAY IN ANTIGEM CHAT RULE
- NEVER output raw `data:image/png;base64,...` in markdown. AntiGem chat does not render base64 data URIs.
- ALWAYS save generated images or screenshots to disk as a `.png` or `.jpg` file (e.g. `/data/user/0/ai.antigem/files/home/projects/generated_images/...`).
- Output the image using its absolute file path: `![caption](/absolute/path/to/image.png)`.






---
---

---

## ⚡ MANDATORY AINEWS AUTONOMOUS & LIVE PROGRESS PROTOCOL
- Whenever the user inputs `/AInews`, `/ainews`, or requests AI news images:
  1. **Live Step-by-Step Progress Updates**: Pipeline ke dauran har live stage ka status update user chat me continuously show karna hai:
     - 📡 Step 1: 50 breaking stories fetching status across 50 categories.
     - 🎨 Step 2: 100 prompts formulation & batch breakdown status.
     - 🖼️ Step 3: Google Flow batches execution updates (Batch 1 to 5 status).
     - 💾 Step 4: Editorial pool sync (`ai_editorial_pool.json`) & GitHub commit/push.
     - 📊 Step 5: Final honest Live Stock Audit & Inventory report.
  2. **100% Transparency & Ground Reality**: Never lie or fabricate numbers. DOM inspection se verified counts hi report karna.
  3. **Auto Sync & Cleanup**: Clean temp cache and push cleanly to GitHub repository.

---

## 🚫 STRICT EVERGREEN SEO URL DIRECTIVE
- NEVER put year numbers (`2024`, `2025`, `2026`, `2027`, etc.) in ANY article URL, slug, or permalink on `krishnavibez.in` or `ainews.krishnavibez.in`.
- Always generate clean, evergreen URLs:
  - ❌ `...-krishna-vishesh-kripa-5-niyam-2026.html`
  - ✅ `...-krishna-vishesh-kripa-5-niyam.html`
- This ensures maximum long-term domain authority and prevents URLs from expiring or looking outdated.

---

## ⚡ MANDATORY KRISHNA ARTICLE PROTOCOL (ZERO REMINDERS)
- Whenever the user runs `/krishna` or asks to publish a spiritual article:
  1. ALWAYS generate all 4 images directly in **Google Flow** FIRST (1 Hero Thumbnail + 3 in-article).
  2. ALWAYS extract the images from Google Flow via canvas/Base64 as clean, valid 16:9 JPEGs into `/images/articles/`.
  3. NEVER use temporary or generic fallback images. The article must ONLY be assembled and deployed AFTER Google Flow images are generated and saved.
  4. NEVER include year numbers (`2024`, `2025`, `2026`, etc.) in URLs or filenames.
  5. The entire process must be 100% end-to-end autonomous without asking the user or requiring them to remind about images.

---

## 💥 HIGH-CTR VIRAL THUMBNAIL TYPOGRAPHY DIRECTIVE
- Every spiritual article thumbnail MUST have a curiosity-inducing, psychological hook text written **DIRECTLY IN THE GOOGLE FLOW IMAGE** (no post-processing overlay).
  - **Hook text**: Extracted from article (2-4 words, Hindi Devanagari) and included in the Google Flow prompt itself.
  - **Style**: Bold massive 3D Hindi text with thick black outline + glow, vibrant high-contrast YouTube thumbnail colors, YouTube video jesi best text likhi hui image.
- No `create_viral_thumbnail.py` or alag HTML/script se text overlay nahi hoga — saara text Flow prompt mein hi bataya jayega.
- This creates maximum CTR on Google Discover, WhatsApp sharing, and mobile feeds, compelling the user to click immediately.
- This is 100% automated in `/krishna` without needing user reminders.

---

## 🔒 PERMANENT UI LOCK DIRECTIVE (NEVER TOUCH APPROVED UI)
- The approved website UI layout, styles, navigation, mobile view, and desktop grid for `krishnavibez.in` are PERMANENTLY LOCKED.
- Under NO circumstance should the UI design, CSS architecture, card layouts, header, footer, or responsive styles be modified, altered, or refactored unless the user EXPLICITLY commands to change the UI.
- All future article additions MUST strictly insert within the existing `.article-card` structure without modifying global stylesheets or grid structures.


## Catbox Image Pool Auto-Recycle Rule (500-URL Pool)
- Always pick an **unused** Catbox URL matching the article's **category** from `ainews_image_manifest.json` / `world_ai_images_uploaded.json`.
- If all URLs for that category are marked as **used** (or the 500-URL pool runs out for that category), **automatically recycle/restore** the used URLs of that same category back into the available pool and pick from them so no article ever has a missing image.

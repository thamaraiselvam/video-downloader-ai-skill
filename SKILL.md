---
name: download-any-video-from-web-page
description: Download all videos, PDFs, documents, text and external links from a course, playlist, lecture series or content library the user is entitled to access, then verify everything and write a full report. Use when the user asks to download/save/archive videos or learning material (including pages with no download button) into organised folders.
---

# download-any-video-from-web-page

Archive content the **user is entitled to access** (own purchases, own uploads, public or openly licensed media) into an organised folder, verify it, and report what was and was not captured.

Works with any agent that can run shell commands (Copilot CLI, Claude Code, Gemini CLI, Codex, ChatGPT with a shell, etc.). A browser-control tool (CDP/Playwright/MCP) is needed only for pages that require login or JavaScript.

## 0. Rules

- Only download content the user has legitimate access to. Never bypass DRM, paywalls or logins; if content is DRM-encrypted (Widevine/FairPlay), report it as "not capturable" and move on.
- Use the user's own logged-in browser session; never ask for or store passwords. Stop and ask on login/MFA/captcha.
- Be polite: sequential requests, 2-5 s pauses, no parallel hammering. If the site shows a block / rate-limit / 403 / captcha, **stop immediately**, tell the user, and resume only when told. Do not "retry harder".
- Do the minimum site requests needed: enumerate once, save results to disk, download from the saved list.
- Do not invent success. Everything is verified from files on disk.

## 1. Inputs (ask once, in a single question, only for what is missing)

| Input | Default |
|---|---|
| Start URL(s) (course, playlist, page, file list) | required |
| Output folder | `~/Downloads/<Course Name>/` (tell the user; let them override) |
| What to fetch | videos + PDFs/files + docs + text + external links |
| Auth | existing logged-in browser session (`--cookies-from-browser <browser>`) |
| Quality | best available |

Examples of valid requests: "download this course", "save every PDF and video from this playlist to ~/Courses", "archive this lecture series; skip videos, only PDFs".

## 2. Setup check

```bash
python3 scripts/webdl.py --help
command -v yt-dlp ffmpeg ffprobe   # install if missing: brew install yt-dlp ffmpeg | pip install yt-dlp
```

## 3. Workflow

1. **Init** the folder + manifest: `python3 scripts/webdl.py init --name "<Course Name>" [--out DIR]`
2. **Enumerate** every item (see `references/discovery.md`): sections, titles, order, and for each the media/file/link URLs plus the displayed duration. Walk *all* sections and pages, including collapsed/lazy-loaded ones. Save the raw enumeration to disk.
3. **Register** each item with `add` (kind = `video | pdf | file | doc | text | link`). Use numbered names: section `"2. Topic"` -> folder `02 Topic`; title `"2.3 Lesson"` -> `2.3 Lesson.mp4`. Pass `--minutes` from the page's displayed duration to enable duration checks, and `--referer` when the host requires it.
4. **Acquire URLs** that are not directly visible using the ladder in `references/strategies.md` (no download button? start there).
5. **Download**: `python3 scripts/webdl.py download --out DIR [--only video pdf] [--cookies-from-browser chrome]`. Resumable: rerun to retry failures.
6. **Quizzes / interactive pages**: screenshot each state and assemble a PDF (`references/strategies.md`, "Interactive content"). Do not submit answers unless the user asks; warn that clicking may alter their progress.
7. **Verify**: `python3 scripts/webdl.py verify --out DIR` (ffprobe audio+video streams, duration vs expected, PDF magic bytes, no `.part` leftovers, HTML-pretending-to-be-PDF detection). Delete junk it flags and re-download.
8. **Re-count against the source**: compare the number of items found on the site with the manifest; list anything missing.
9. **Report**: `python3 scripts/webdl.py report --out DIR` -> `DIR/REPORT.md` (found / downloaded / verified / failed per kind, total duration, size, per-item table, "Not captured" list). Give the user a short summary and the path.

## 4. Output layout

```
<Output>/<Course Name>/
  01 Section/
    1.1 Lesson.mp4
    1.2 Handout.pdf
    1.3 Notes.txt            # lecture text + its external links
    External Links.txt       # links not downloaded
  02 Section/...
  manifest.json
  REPORT.md
```

External (non-downloadable) links go to the txt of the lecture that referenced them and/or `External Links.txt`, with the same prefix numbering. Cloud documents are exported as PDF with ` (Doc)` suffix; public video links are downloaded as videos.

## 5. Failure handling

- 403 / expired signed URL: re-capture a fresh URL right before downloading (tokens often live minutes).
- Blocked / captcha / rate limit: stop, report, wait for the user.
- A "PDF" that is HTML: it was a login page or a link; delete it and re-resolve.
- Unavailable/private/removed media: record as failed with the reason; never silently skip.
- Always finish with the honest "Not captured" list.

See `references/strategies.md`, `references/discovery.md`, `references/report-template.md`.

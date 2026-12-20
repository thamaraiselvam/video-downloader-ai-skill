---
name: video-downloader
description: Download any video from a web page - a single video, a page with several videos, a playlist, a channel, a course or a whole content library - plus any PDFs, documents, text and external links on it, then verify everything and write a report. Use when the user asks to download/save/archive a video or videos, including pages with no download button.
---

# video-downloader

Save videos and related material from **any web page** (one video, several videos on a page, a playlist, a channel, a course, a series) into an organised folder, verify it, and report what was and was not captured. Only for content the **user is entitled to access** (own purchases, own uploads, public or openly licensed media).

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
| Start URL(s): a video page, playlist, channel, course, series, or a list of links | required |
| Output folder | `~/Downloads/<Name>/` (name = page/playlist/course title; tell the user; let them override). A single video goes straight into this folder. |
| What to fetch | videos + PDFs/files + docs + text + external links |
| Auth | existing logged-in browser session (`--cookies-from-browser <browser>`) |
| Quality | best available |

Examples of valid requests: "download this video", "get all videos on this page", "download this course", "save every PDF and video from this playlist to ~/Courses", "archive this lecture series; skip videos, only PDFs".

## 2. Setup check

```bash
python3 scripts/webdl.py --help
command -v yt-dlp ffmpeg ffprobe   # install if missing: brew install yt-dlp ffmpeg | pip install yt-dlp
```

## 3. Workflow

1. **Init** the folder + manifest: `python3 scripts/webdl.py init --name "<Page, playlist or course name>" [--out DIR]`
2. **Enumerate** every item (see `references/discovery.md`): sections, titles, order, and for each the media/file/link URLs plus the displayed duration. Walk *all* sections and pages, including collapsed/lazy-loaded ones. Save the raw enumeration to disk.
3. **Register** each item with `add` (kind = `video | pdf | file | doc | text | link`). Sections only exist for multi-part sources (courses, series); for a single video or flat list omit `--section`. Use numbered names: section `"2. Topic"` -> folder `02 Topic`; title `"2.3 Lesson"` -> `2.3 Lesson.mp4`. Pass `--minutes` from the page's displayed duration to enable duration checks, and `--referer` when the host requires it.
4. **Acquire URLs** that are not directly visible using the ladder in `references/strategies.md` (no download button? start there).
5. **Download**: `python3 scripts/webdl.py download --out DIR [--only video pdf] [--cookies-from-browser chrome]`. Resumable: rerun to retry failures.
6. **Quizzes / interactive pages**: screenshot each state and assemble a PDF (`references/strategies.md`, "Interactive content"). Do not submit answers unless the user asks; warn that clicking may alter their progress.
7. **Verify**: `python3 scripts/webdl.py verify --out DIR` (ffprobe audio+video streams, duration vs expected, PDF magic bytes, no `.part` leftovers, HTML-pretending-to-be-PDF detection). Delete junk it flags and re-download.
8. **Re-count against the source**: compare the number of items found on the site with the manifest; list anything missing.
9. **Report**: `python3 scripts/webdl.py report --out DIR` -> `DIR/REPORT.md` (found / downloaded / verified / failed per kind, total duration, size, per-item table, "Not captured" list). Give the user a short summary and the path.

## 4. Output layout

```
<Output>/<Name>/            # single video or flat list: files sit directly here, no section folders
  01 Section/
    1.1 Lesson.mp4
    1.2 Handout.pdf
    1.3 Notes.txt            # page/lecture text + its external links
    External Links.txt       # links not downloaded
  02 Section/...
  manifest.json
  REPORT.md
```

External (non-downloadable) links go to the txt of the item that referenced them and/or `External Links.txt`, with the same prefix numbering. Cloud documents are exported as PDF with ` (Doc)` suffix; public video links are downloaded as videos.

## 5. Failure handling

- 403 / expired signed URL: re-capture a fresh URL right before downloading (tokens often live minutes).
- Blocked / captcha / rate limit: stop, report, wait for the user.
- A "PDF" that is HTML: it was a login page or a link; delete it and re-resolve.
- Unavailable/private/removed media: record as failed with the reason; never silently skip.
- Always finish with the honest "Not captured" list.

See `references/strategies.md`, `references/discovery.md`, `references/report-template.md`.

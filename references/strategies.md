# Acquisition strategies (use in order; stop at the first that works)

Goal: get a URL (or bytes) that `mediagrab.py download` or a CLI tool can fetch. Try cheap, quiet methods before heavy ones.

## Video

| # | Situation | Method |
|---|---|---|
| 1 | Link is on a public/supported site | `yt-dlp <url>` directly (`mediagrab add --kind video`). Check `yt-dlp --list-extractors` if unsure. |
| 2 | Needs login | `yt-dlp --cookies-from-browser chrome <url>` (user's own session). |
| 3 | Embedded player (`<iframe>`, `<video>`) | Read the iframe `src` / `<video src>` / `<source src>` from the DOM and give *that* to yt-dlp with `--referer <page url>`. Embed hosts often check Referer/Origin. |
| 4 | Page has JSON/oEmbed/config blob | Search page HTML and `<script>` tags for `.m3u8`, `.mpd`, `.mp4`, `"hls"`, `"progressive"`, `"sources"`. Fetch the config URL and pick the best rendition. |
| 5 | No download button, stream is HLS/DASH | Capture the manifest the player itself requests (see "Network capture"), then `yt-dlp -f 'bv*+ba/b' --merge-output-format mp4 --referer <embed origin> '<manifest>'`, or `ffmpeg -headers "Referer: ..." -i '<m3u8>' -c copy out.mp4`. |
| 6 | Manifest URL gives 403 when replayed | It is signed/short-lived and often tied to headers. Capture it in the browser and download **immediately** (seconds), passing the same Referer/Origin/User-Agent/cookies. Do not store it for later; re-capture per item. |
| 7 | Video is split into separate audio/video or many segments | yt-dlp merges automatically; for raw segments use ffmpeg concat of the segment list. |
| 8 | Only a browser extension/button exists | Use the extension's detected URL, then step 5. |
| 9 | Fully DRM-protected (EME/Widevine) | Not capturable legitimately. Record as "DRM - not captured". Do **not** attempt circumvention. |
| 10 | Last resort for content the user owns and that is unprotected but unreachable | Ask the user whether to screen-record locally (e.g. `ffmpeg -f avfoundation`) rather than doing it silently. |

### Network capture (browser tool with CDP)

```python
cdp("Network.enable")
drain_events()                      # clear
goto_url(embed_or_lecture_url)      # player starts and requests its manifest
time.sleep(3)
urls = [e["params"]["request"]["url"] for e in drain_events()
        if e.get("method") == "Network.requestWillBeSent"]
manifest = next(u for u in urls if ".m3u8" in u or ".mpd" in u)   # prefer "master"/"manifest"
```

Equivalent: DevTools > Network > filter `m3u8|mpd|mp4` > copy URL. With Playwright use `page.on("request", ...)`. Start playback with a click if autoplay is blocked.

### Quick probes

```bash
yt-dlp -F '<url>'                         # formats
yt-dlp --dump-json '<url>' | head -c 800  # metadata, duration
curl -sI -H 'Referer: <r>' '<url>'        # 200 vs 403
ffprobe -v error -show_format '<url>'     # does the stream open?
```

## Documents and files

| Situation | Method |
|---|---|
| Direct `.pdf`/`.zip`/`.pptx` link | `mediagrab add --kind pdf|file`; host cookies via `--cookie` if needed. |
| Embedded PDF viewer (`<embed>`, `<iframe src=viewer?file=...>`) | Decode the real file URL from the viewer's `file=` query parameter (URL-decode) and download that. |
| "Attachment" link | Download, then check magic bytes: `%PDF` = PDF; `<!DOCTYPE`/`<html` = it was just a link or login page - delete it and treat as an external link. |
| Cloud document link | Use the provider's export-as-PDF URL (e.g. `.../d/<id>/export?format=pdf`), `--kind doc`. Private docs require the user's session. |
| Web page / article / lecture text | Save visible text to `.txt` (title, source URL, body, links). For layout-sensitive pages, print to PDF via the browser (`Page.printToPDF`). |
| Slides / images only | Download each image; combine to PDF (Pillow `save(..., save_all=True)` or `img2pdf`). |
| External link (non-downloadable site) | Do not fetch; list it in the lecture txt and `External Links.txt` as `Title: URL`. If it is a public video, download as video. |

## Interactive content (quizzes, exercises)

1. Walk each question/state; screenshot after each meaningful state (`Page.captureScreenshot`).
2. Assemble into one PDF named `<title> (screenshots).pdf` in the same section folder.
3. Do not choose answers on the user's behalf unless asked; tell them scores/progress may be affected if you must interact.

## Pagination / hidden content checklist

- Expand every collapsed section; scroll lazily loaded lists to the end.
- Follow "next lesson" until it loops or disappears; compare with the sidebar count.
- Some sites change layout mid-job: re-inspect the DOM rather than reusing stale selectors.
- Signed embed URLs expire (minutes-hours): re-enumerate just those items if downloads start failing.

#!/usr/bin/env python3
"""webdl - manifest-driven downloader, verifier and reporter.

Stdlib only. External tools used when present: yt-dlp, ffmpeg/ffprobe.

Workflow: init -> add (one per item) -> download -> verify -> report
The manifest (<out>/manifest.json) is the single source of truth, so every
step is resumable and the final report is generated from what is on disk.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request

KINDS = ("video", "pdf", "file", "doc", "text", "link")
VIDEO_EXT = (".mp4", ".mkv", ".webm", ".mov", ".m4v")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"


def clean(s):
    s = re.sub(r'[\\/:*?"<>|]', "-", s or "")
    return re.sub(r"\s+", " ", s).strip().rstrip(".") or "untitled"


def default_root(name):
    return os.path.join(os.path.expanduser("~/Downloads"), clean(name))


def mpath(out):
    return os.path.join(out, "manifest.json")


def load(out):
    with open(mpath(out)) as f:
        return json.load(f)


def save(out, m):
    tmp = mpath(out) + ".tmp"
    with open(tmp, "w") as f:
        json.dump(m, f, indent=2, ensure_ascii=False)
    os.replace(tmp, mpath(out))


def section_dir(m, section):
    if not section:
        return ""  # single video / flat list: no section folder
    secs = m.setdefault("sections", [])
    if section not in secs:
        secs.append(section)
    mt = re.match(r"\s*(\d+)\s*[.)-]?\s*(.*)", section)
    if mt and mt.group(2):
        num, label = int(mt.group(1)), mt.group(2)
    else:
        num, label = secs.index(section) + 1, section
    return f"{num:02d} {clean(label)}"


def ext_for(kind):
    return {"video": ".mp4", "pdf": ".pdf", "doc": ".pdf", "text": ".txt"}.get(kind, "")


def cmd_init(a):
    out = os.path.expanduser(a.out) if a.out else default_root(a.name)
    os.makedirs(out, exist_ok=True)
    if not os.path.exists(mpath(out)):
        save(out, {"name": a.name, "root": out, "created": time.strftime("%Y-%m-%d %H:%M:%S"), "items": []})
    print(out)


def cmd_add(a):
    out = os.path.expanduser(a.out)
    m = load(out)
    if a.kind not in KINDS:
        sys.exit(f"kind must be one of {KINDS}")
    folder = section_dir(m, a.section)
    title = clean(a.title)
    if a.kind == "doc":
        title += " (Doc)"
    item = {"section": a.section, "title": a.title, "kind": a.kind, "url": a.url,
            "referer": a.referer, "expected_minutes": a.minutes, "status": "pending", "note": ""}
    if a.kind == "text":
        body = open(a.text_file).read() if a.text_file else (a.text or "")
        item["text"] = body
    if a.kind == "link":
        item["path"] = os.path.join(folder, "External Links.txt")
    elif a.kind == "file":
        item["path"] = os.path.join(folder, title)  # extension is resolved at download time
    else:
        item["path"] = os.path.join(folder, title + ext_for(a.kind))
    if any(i["path"] == item["path"] and i["url"] == item["url"] for i in m["items"]):
        print("exists", item["path"])
        return
    m["items"].append(item)
    save(out, m)
    print("added", item["path"])


def rewrite_doc_url(url):
    mt = re.match(r"https://docs\.google\.com/(document|presentation|spreadsheets)/d/([\w-]+)", url)
    if mt:
        kind, did = mt.groups()
        return f"https://docs.google.com/{kind}/d/{did}/export?format=pdf"
    return url


def http_get(url, dest, referer=None, cookie=None):
    h = {"User-Agent": UA}
    if referer:
        h["Referer"] = referer
    if cookie:
        h["Cookie"] = cookie
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=120) as r, open(dest + ".part", "wb") as f:
        shutil.copyfileobj(r, f)
        ctype = r.headers.get("Content-Type", "")
        cd = r.headers.get("Content-Disposition", "")
    os.replace(dest + ".part", dest)
    return ctype, cd


def ytdlp(url, dest, a, referer=None):
    if not shutil.which("yt-dlp"):
        raise RuntimeError("yt-dlp not installed (brew install yt-dlp / pip install yt-dlp)")
    cmd = ["yt-dlp", "-f", "bv*+ba/b", "--merge-output-format", "mp4", "--no-playlist",
           "--retries", "5", "--fragment-retries", "10", "-o", dest]
    if referer:
        cmd += ["--referer", referer]
    if a.cookies_from_browser:
        cmd += ["--cookies-from-browser", a.cookies_from_browser]
    if a.cookies:
        cmd += ["--cookies", a.cookies]
    for hdr in a.header or []:
        cmd += ["--add-header", hdr]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(dest):
        raise RuntimeError((r.stderr or r.stdout).strip().splitlines()[-1][:300] if (r.stderr or r.stdout) else "yt-dlp failed")


def ffmpeg_hls(url, dest, referer=None):
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not installed")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if referer:
        cmd += ["-headers", f"Referer: {referer}\r\nUser-Agent: {UA}\r\n"]
    cmd += ["-i", url, "-c", "copy", "-bsf:a", "aac_adtstoasc", dest]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[-300:])


def cmd_download(a):
    out = os.path.expanduser(a.out)
    m = load(out)
    todo = [i for i in m["items"] if i["status"] in ("pending", "failed") and (not a.only or i["kind"] in a.only)]
    print(f"{len(todo)} item(s) to process")
    for n, it in enumerate(todo, 1):
        path = os.path.join(out, it["path"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if it["kind"] != "link" and it["kind"] != "text" and os.path.exists(path) and os.path.getsize(path) > 0:
            it["status"] = "downloaded"
            save(out, m)
            print(f"[{n}/{len(todo)}] skip (exists) {it['path']}")
            continue
        try:
            if it["kind"] == "text":
                open(path, "w").write(f"{it['title']}\n\n{it.get('text', '')}\n")
            elif it["kind"] == "link":
                line = f"{it['title']}: {it['url']}\n"
                existing = open(path).read() if os.path.exists(path) else ""
                if line not in existing:
                    open(path, "a").write(line)
            elif it["kind"] in ("pdf", "doc", "file"):
                url = rewrite_doc_url(it["url"]) if it["kind"] == "doc" else it["url"]
                ctype, cd = http_get(url, path, it.get("referer"), a.cookie)
                if it["kind"] == "file" and not os.path.splitext(path)[1]:
                    mt = re.search(r'filename="?([^";]+)"?', cd or "")
                    ext = os.path.splitext(mt.group(1))[1] if mt else (os.path.splitext(urllib.parse.urlparse(url).path)[1] or ".bin")
                    os.replace(path, path + ext)
                    it["path"] += ext
            elif it["kind"] == "video":
                if re.search(r"\.m3u8(\?|$)", it["url"]) and a.hls == "ffmpeg":
                    ffmpeg_hls(it["url"], path, it.get("referer"))
                else:
                    ytdlp(it["url"], path, a, it.get("referer"))
            it["status"] = "downloaded"
            it["note"] = ""
            print(f"[{n}/{len(todo)}] ok   {it['path']}")
        except Exception as e:  # keep going; failures are reported
            it["status"] = "failed"
            it["note"] = str(e)[:300]
            print(f"[{n}/{len(todo)}] FAIL {it['path']}: {it['note']}")
        save(out, m)
        time.sleep(a.sleep)


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type",
                        "-show_entries", "format=duration", "-of", "json", path], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        kinds = {s["codec_type"] for s in j.get("streams", [])}
        return float(j["format"]["duration"]), kinds
    except Exception:
        return 0.0, set()


def check(it, path):
    """Return (ok, detail, minutes)."""
    k = it["kind"]
    if k == "link":
        ok = os.path.exists(path) and it["url"] in open(path).read()
        return ok, "link listed" if ok else "link missing", 0
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return False, "missing/empty", 0
    if k == "text":
        return True, f"{os.path.getsize(path)} bytes", 0
    with open(path, "rb") as f:
        head = f.read(16)
    if k in ("pdf", "doc"):
        ok = head.startswith(b"%PDF")
        return ok, "valid PDF" if ok else "NOT a PDF (likely HTML/login page)", 0
    if k == "video":
        if not shutil.which("ffprobe"):
            return os.path.getsize(path) > 100000, "ffprobe missing; size only", 0
        dur, kinds = probe(path)
        mins = dur / 60
        if "video" not in kinds:
            return False, "no video stream", mins
        if "audio" not in kinds:
            return False, "no audio stream", mins
        exp = it.get("expected_minutes")
        if exp and abs(mins - exp) > max(0.5, exp * 0.15):
            return False, f"duration {mins:.1f}m vs expected {exp}m", mins
        return True, f"{mins:.1f} min", mins
    return True, f"{os.path.getsize(path)} bytes", 0


def cmd_verify(a):
    out = os.path.expanduser(a.out)
    m = load(out)
    bad = 0
    for it in m["items"]:
        if it["status"] not in ("downloaded", "verified"):
            continue
        ok, detail, mins = check(it, os.path.join(out, it["path"]))
        it["status"] = "verified" if ok else "failed"
        it["detail"] = detail
        it["minutes"] = round(mins, 2)
        if not ok:
            if it["kind"] in ("pdf", "doc") and os.path.exists(os.path.join(out, it["path"])):
                os.remove(os.path.join(out, it["path"]))
            it["note"] = detail
            bad += 1
            print("BAD", it["path"], "-", detail)
    save(out, m)
    stray = [os.path.join(d, f) for d, _, fs in os.walk(out) for f in fs if f.endswith((".part", ".ytdl", ".tmp")) and f != "manifest.json.tmp"]
    print(f"verified: {sum(i['status'] == 'verified' for i in m['items'])}/{len(m['items'])}; bad: {bad}; stray partials: {len(stray)}")
    for s in stray:
        print("STRAY", s)
    return 1 if bad or stray else 0


def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB":
            return f"{n:.1f} {u}"
        n /= 1024


def cmd_report(a):
    out = os.path.expanduser(a.out)
    m = load(out)
    items = m["items"]
    by = {k: [i for i in items if i["kind"] == k] for k in KINDS}
    ver = lambda L: sum(i["status"] == "verified" for i in L)
    vmin = sum(i.get("minutes", 0) for i in by["video"] if i["status"] == "verified")
    size = sum(os.path.getsize(os.path.join(out, i["path"])) for i in items
               if i["kind"] not in ("link", "text") and os.path.exists(os.path.join(out, i["path"])))
    lines = [f"# {m['name']} - Download Report", "", f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}", "",
             "## Summary", "", "| Kind | Found | Downloaded | Verified | Failed |", "|---|---|---|---|---|"]
    for k in KINDS:
        L = by[k]
        if L:
            lines.append(f"| {k} | {len(L)} | {sum(i['status'] in ('downloaded', 'verified') for i in L)} | {ver(L)} | {sum(i['status'] == 'failed' for i in L)} |")
    lines += ["", f"- Total items: {len(items)}; verified: {ver(items)}; failed/pending: {len(items) - ver(items)}",
              f"- Verified video duration: {vmin:.1f} min ({vmin / 60:.2f} h)", f"- Size on disk: {human(size)}", ""]
    missing = [i for i in items if i["status"] != "verified"]
    lines += ["## Not captured", ""]
    lines += [f"- [{i['kind']}] {i['title']} ({i['status']}): {i.get('note') or 'not attempted'}" for i in missing] or ["- None"]
    lines += ["", "## Items", "", "| Section | Title | Kind | Status | Detail | Path |", "|---|---|---|---|---|---|"]
    for i in items:
        lines.append(f"| {i['section']} | {i['title']} | {i['kind']} | {i['status']} | {i.get('detail', '')} | {i['path']} |")
    open(os.path.join(out, "REPORT.md"), "w").write("\n".join(lines) + "\n")
    print(os.path.join(out, "REPORT.md"))


def cmd_status(a):
    m = load(os.path.expanduser(a.out))
    from collections import Counter
    print(dict(Counter((i["kind"], i["status"]) for i in m["items"])))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("init", help="create output folder + manifest (default ~/Downloads/<name>)")
    s.add_argument("--name", required=True)
    s.add_argument("--out")
    s.set_defaults(f=cmd_init)
    s = sp.add_parser("add", help="register one item")
    s.add_argument("--out", required=True)
    s.add_argument("--section", default="", help='optional grouping, e.g. "1. Introduction"; omit for a single video or flat list')
    s.add_argument("--title", required=True, help='e.g. "1.1 Welcome" or the video title')
    s.add_argument("--kind", required=True, choices=KINDS)
    s.add_argument("--url", default="")
    s.add_argument("--referer")
    s.add_argument("--minutes", type=float, help="expected duration shown by the site, for verification")
    s.add_argument("--text")
    s.add_argument("--text-file")
    s.set_defaults(f=cmd_add)
    s = sp.add_parser("download", help="download pending/failed items (resumable)")
    s.add_argument("--out", required=True)
    s.add_argument("--only", nargs="*", choices=KINDS)
    s.add_argument("--sleep", type=float, default=2.0, help="seconds between items (be polite)")
    s.add_argument("--cookies-from-browser", help="e.g. chrome, firefox, safari")
    s.add_argument("--cookies", help="Netscape cookies.txt")
    s.add_argument("--cookie", help="raw Cookie header for direct file downloads")
    s.add_argument("--header", action="append", help="extra header 'Name: value' for yt-dlp")
    s.add_argument("--hls", choices=("ytdlp", "ffmpeg"), default="ytdlp")
    s.set_defaults(f=cmd_download)
    s = sp.add_parser("verify", help="ffprobe / PDF magic / non-empty checks")
    s.add_argument("--out", required=True)
    s.set_defaults(f=cmd_verify)
    s = sp.add_parser("report", help="write REPORT.md")
    s.add_argument("--out", required=True)
    s.set_defaults(f=cmd_report)
    s = sp.add_parser("status")
    s.add_argument("--out", required=True)
    s.set_defaults(f=cmd_status)
    a = p.parse_args()
    sys.exit(a.f(a) or 0)


main()

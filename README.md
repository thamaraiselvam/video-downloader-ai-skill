<p align="center"><img src="assets/cover-minimal.png" alt="video-downloader-ai-skill: download any video from any web page" width="100%"></p>

# video-downloader-ai-skill

**Website: https://thamaraiselvam.github.io/video-downloader-ai-skill/**

An installable, agent-agnostic skill/prompt that makes an AI coding agent download videos and related material from **any web page** - a single video, several videos on a page, a playlist or a channel - that you are entitled to access. It verifies everything and writes a full report.

## 1. Install (one prompt)

Paste this into your AI agent (Copilot CLI, Claude Code, Gemini CLI, Codex, Cursor...). It figures out where and how to install itself:

```
Install the video-downloader-ai-skill skill. Read https://raw.githubusercontent.com/thamaraiselvam/video-downloader-ai-skill/main/INSTALL.md and follow it for this agent.
```

Then just ask, e.g. `Download every video on this page: <URL>`.

> Use only for content you own or are licensed/permitted to save. It does not and will not bypass DRM, paywalls or logins. Respect each site's terms.

## 2. How it works

- Works with GitHub Copilot CLI, Claude Code, Gemini CLI, Codex, Cursor, or any agent that can run shell commands.
- Downloads **all** the material on the page: videos, PDFs, documents, text and external links.
- Includes a small dependency-free CLI (`scripts/webdl.py`) for a resumable, manifest-driven pipeline: `init -> add -> download -> verify -> report`.
- Covers many acquisition methods, including pages **with no download button** (player embeds, HLS/DASH manifest capture, referer/signed-URL handling, embedded PDF viewers, cloud-doc export, quiz screenshots).
- Output defaults to `~/Downloads/<Name>/`; you can choose another folder.

What the agent does:

1. Enumerates every section/item once and saves it.
2. Picks the cheapest working acquisition method per item (see [`references/strategies.md`](references/strategies.md)).
3. Downloads sequentially and politely; stops if blocked.
4. Verifies (ffprobe streams + duration, PDF signature, leftovers, count vs source).
5. Writes `REPORT.md`: found / downloaded / verified / failed, durations, sizes, and a "Not captured" list.

## 3. Install (manual)

Requirements: `python3`, and ideally `yt-dlp` + `ffmpeg` (`brew install yt-dlp ffmpeg` or `pip install yt-dlp`). For login-gated pages, a browser-control tool the agent can use (browser-use, Playwright, Chrome DevTools MCP...).

```bash
git clone https://github.com/thamaraiselvam/video-downloader-ai-skill.git
```

Pick one:

| Agent | Install |
|---|---|
| **Skill-format agents** (Copilot CLI, Claude Code, others) | copy/symlink the folder to your skills dir, e.g. `~/.claude/skills/video-downloader-ai-skill`, `~/.agents/skills/video-downloader-ai-skill`, or `<project>/.github/skills/video-downloader-ai-skill` |
| **Gemini CLI** | add to `GEMINI.md`: `@/path/to/video-downloader-ai-skill/SKILL.md`, or paste `prompts/video-downloader-ai-skill.prompt.md` |
| **Codex / AGENTS.md agents** | append `prompts/video-downloader-ai-skill.prompt.md` to `AGENTS.md` |
| **ChatGPT / any chat UI** | paste `prompts/video-downloader-ai-skill.prompt.md` as the first message (works best with a shell/browser tool) |

## 4. Use

<p align="center"><img src="assets/usage-terminal.png" alt="Example agent session: download, verify and report" width="100%"></p>

Just ask:

```
Download the video on this page: <URL>
```
```
Download every video on this page: <URL>
```
```
Download all videos and PDFs from this page: <URL>
```
```
Save every PDF and video from <URL> to ~/Videos/MyFolder
```
```
Archive this playlist <URL>, videos only, 720p max
```
```
I'm logged in in Chrome. Grab all materials from <URL> (videos, PDFs, docs), verify them, and give me a full report.
```

If you don't give an output folder, the agent uses `~/Downloads/<Name>/` and tells you.

### CLI directly

```bash
S=scripts/webdl.py
OUT=$(python3 $S init --name "My Videos")                       # ~/Downloads/My Videos
python3 $S add --out "$OUT" --section "1. Intro" --title "1.1 Welcome" --kind video --url <video-or-embed-url> --referer <page-url> --minutes 5
python3 $S add --out "$OUT" --section "1. Intro" --title "1.2 Slides"  --kind pdf   --url <pdf-url>
python3 $S add --out "$OUT" --section "1. Intro" --title "1.3 Reading" --kind doc   --url <cloud-doc-url>
python3 $S add --out "$OUT" --section "1. Intro" --title "1.4 Notes"   --kind text  --text-file notes.txt
python3 $S add --out "$OUT" --section "1. Intro" --title "Reference"   --kind link  --url <external-url>
python3 $S download --out "$OUT" --cookies-from-browser chrome
python3 $S verify   --out "$OUT"
python3 $S report   --out "$OUT"                                # -> REPORT.md
```

## 5. Layout

```
SKILL.md                  skill entry point
prompts/video-downloader-ai-skill.prompt.md   self-contained paste-in prompt
scripts/webdl.py      manifest downloader / verifier / reporter
references/               strategies, discovery, report checklist
```

## License

MIT

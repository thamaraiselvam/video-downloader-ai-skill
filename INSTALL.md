# Install instructions (for AI agents)

You are an AI agent asked to install the **video-downloader-ai-skill** skill. Follow these steps; ask the user only if something is ambiguous.

Repo: https://github.com/thamaraiselvam/video-downloader-ai-skill

## 1. Detect which agent you are and the install location

Ask yourself which agent/runtime you are, then choose the first matching target. Prefer the user's global scope unless they asked for project-only.

| You are | Install as |
|---|---|
| GitHub Copilot CLI / VS Code Copilot | `~/.copilot/skills/video-downloader-ai-skill/` (global) or `<project>/.github/skills/video-downloader-ai-skill/` |
| Claude Code | `~/.claude/skills/video-downloader-ai-skill/` or `<project>/.claude/skills/video-downloader-ai-skill/` |
| Other agent with a skills directory (e.g. `~/.agents/skills/`) | `<that dir>/video-downloader-ai-skill/` |
| Gemini CLI | clone to `~/.gemini/video-downloader-ai-skill/` and add the line `@~/.gemini/video-downloader-ai-skill/SKILL.md` to `~/.gemini/GEMINI.md` |
| Codex / Cursor / any `AGENTS.md`-style agent | clone to `~/.agents/video-downloader-ai-skill/` and append the contents of `prompts/video-downloader-ai-skill.prompt.md` to the agent's instruction file (`AGENTS.md`, `.cursor/rules/`, etc.) |
| Chat UI with no file access | Tell the user to paste `prompts/video-downloader-ai-skill.prompt.md` into the conversation: https://raw.githubusercontent.com/thamaraiselvam/video-downloader-ai-skill/main/prompts/video-downloader-ai-skill.prompt.md |

If unsure, check which of those directories already exist on this machine and use that one.

## 2. Fetch the files

```bash
git clone --depth 1 https://github.com/thamaraiselvam/video-downloader-ai-skill.git <TARGET_DIR>
rm -rf <TARGET_DIR>/.git
```

If `git` is unavailable, download the archive `https://github.com/thamaraiselvam/video-downloader-ai-skill/archive/refs/heads/main.tar.gz` and extract it into `<TARGET_DIR>`.
If `<TARGET_DIR>` already exists, replace it (it is a previous install of this skill).

## 3. Check dependencies (do not install system packages without telling the user)

```bash
python3 --version
command -v yt-dlp ffmpeg ffprobe
```

- `python3` is required.
- `yt-dlp` and `ffmpeg`/`ffprobe` are strongly recommended. If missing, offer: `brew install yt-dlp ffmpeg` (macOS), `pip install yt-dlp` plus `apt install ffmpeg` (Linux), or `winget install yt-dlp ffmpeg` (Windows).
- For login-gated or JavaScript pages, a browser-control tool (browser-use, Playwright, Chrome DevTools MCP) is helpful but optional.

## 4. Verify

```bash
python3 <TARGET_DIR>/scripts/webdl.py --help
```

It should print the sub-commands `init add download verify report status`.

## 5. Tell the user

Reply in 3-5 lines: where it was installed, whether dependencies are present, whether the agent must be restarted/reloaded to pick up the skill, and an example request, e.g. "Download all videos and PDFs from <URL>".

Only content the user is entitled to access may be downloaded; the skill never circumvents DRM or logins.

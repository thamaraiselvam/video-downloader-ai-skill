# Report checklist

`mediagrab.py report` produces `REPORT.md`. Before telling the user "done", confirm:

- [ ] Items found on source == items in manifest (state both numbers)
- [ ] Per kind: found / downloaded / verified / failed
- [ ] Every video: audio + video stream, duration within ~15% of the displayed length
- [ ] Every PDF starts with `%PDF`; no HTML masquerading as files
- [ ] No `.part`, `.ytdl`, `.tmp` leftovers
- [ ] Total verified duration, total size, output path
- [ ] "Not captured" lists every gap with a reason (DRM, unavailable, blocked, not attempted)
- [ ] Caveats (e.g. quiz interaction affected progress)

Final message to the user: 5-8 lines, numbers first, path to `REPORT.md`, then gaps.

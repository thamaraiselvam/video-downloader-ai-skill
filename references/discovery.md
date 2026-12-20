# Discovery: enumerating everything once

Spend site requests here, then work from disk.

1. Open the start URL in the user's logged-in browser (reuse one tab).
2. Find the structure: sidebar / table of contents / playlist / sitemap. Record `section`, `title`, `href`, displayed duration.
3. Visit each item **once**; for each extract and save to a local JSON file:
   - media: `<video>`, `<source>`, `<iframe src>` (player embeds), links ending in media extensions
   - files: `<a href>` ending in `.pdf/.zip/.docx/.pptx/.xlsx`, embedded viewers (`file=` param), "attachment/download" buttons
   - docs: cloud-document URLs
   - text: main content container's `innerText`
   - links: every other `<a href>` outside the site's own navigation
   - interactive flags: quiz/exercise containers
4. Classify each URL (`kind`) and register it with `mediagrab.py add`.
5. Count: `items on site == items in manifest`. Investigate any gap (hidden sections, locked/not-yet-released items, renamed layouts).

DOM snippet (adapt selectors per site):

```js
({
  title: document.title,
  text: (document.querySelector('main, article, .content') || document.body).innerText,
  iframes: [...document.querySelectorAll('iframe')].map(f => f.src),
  videos: [...document.querySelectorAll('video, video source')].map(v => v.src).filter(Boolean),
  links: [...document.querySelectorAll('a[href]')].map(a => [a.innerText.trim(), a.href]),
})
```

Unknown layout? Use the accessibility tree or `document.body.innerText` first; screenshot only when layout matters.

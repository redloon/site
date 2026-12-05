# Personal Site

- First registered domain `kevinquinn.fun` on 2020-04-25 - first commit of this repo on 2020-05-02.
- Oldest post is from my previous website though - which is supposedly from May 23, 2017.

original theme: [https://github.com/shenoybr/hugo-goa](https://github.com/shenoybr/hugo-goa)

According to docs on [this theme](https://themes.gohugo.io/hugo-future-imperfect-slim/) we should have used git submodule for getting our theme and then altered things by creating a matching file in our site's directory rather than directly editing the other one, as now it's difficult to pull any changes from the original. That is true, but I don't think there seemed to be that much development work going on upstream PLUS odds are we migrate to a different one within a year.

Considering in the future moving my TIL items to `Snippets` like this, less pressure to make them useful https://leerob.io/snippets.

## Artifacts

- Useful things to keep in this repo, but aren't necessarily good for a public website - e.g. original size images, etc.

## Quotes

Run `hugo new quotes/a-passage-worth-keeping.md`, then edit the generated file:

```toml
+++
date = 2026-12-03T12:00:00Z
quote = """
Paste the passage here, without surrounding quotation marks or > prefixes.

Blank lines separate paragraphs; Markdown formatting is supported.
"""
author = "Name of the person quoted"
source_title = "Book, article, or other source"
source_url = "https://example.com/source"
tags = ["reading"]
draft = true
+++
```

Add optional personal commentary as Markdown below the closing `+++`; it appears
in a labeled “My note” panel on the archive and individual page, and in feeds.
Homepage previews use their date as the permalink (or “Permalink” if undated).
Omit any attribution fields that do not apply (including the URL for offline sources)
and omit `tags` if unnecessary. No title is required: the filename supplies the default,
or you can add `title` explicitly. Preview with `make serve-drafts`, then set
`draft = false` to publish to `/quotes/`, the homepage Quotes/All filters, and the feeds.

## Visual QA reviews

The repo-local `.agents/skills/visual-qa-review/` skill documents synthetic-data
testing and delivery of contextual screenshots, playable videos, and findings in
one local HTML page. Keep isolated runs beneath ignored `tmp/visual-qa/`.

Render a review manifest with `make qa-review MANIFEST=tmp/visual-qa/<run>/manifest.json`.
This creates a new `review/` directory beside the manifest with `gallery.html`,
`REPORT.md`, local evidence, and `review-pack.zip`. Use `OUT=...` to select another
new directory; existing packs are never overwritten. The manifest schema lives
in `.agents/skills/visual-qa-review/references/manifest.md`.

## Misc

Link for emoji cheat sheet in Hugo [cheatsheet](https://www.webfx.com/tools/emoji-cheat-sheet/).

Reference for escaping characters [https://www.werockyourweb.com/html-escape-characters/](https://www.werockyourweb.com/html-escape-characters/).

Stealing shortcodes that are incredibly handy from this repo https://learn.netlify.app/en/shortcodes/.

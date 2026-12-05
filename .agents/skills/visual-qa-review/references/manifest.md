# Review manifest

UTF-8 JSON; paths resolve relative to the input manifest. Required fields are
`title`, `summary`, `checks`, `findings`, `media`, `limitations`, and `reproduction`.
Text is plain text, never trusted HTML. Every media entry needs an `id`, `group`,
`kind` (`image` or `video`), `path`, `caption`, and `context`. Finding `media` IDs
associate findings with evidence beside the screenshot/player. Check statuses
are `pass`, `fail`, or `untested`; finding statuses are `open`, `resolved`, or
`unrelated`. Use `details` on checks for observed results, not just expectations.

```json
{
  "title": "Example feature review",
  "summary": "One check passed; mobile remains untested.",
  "checks": [{"name": "Keyboard navigation", "status": "pass", "details": "Enter opens the focused date."}],
  "findings": [{"id": "F1", "title": "Long labels wrap", "status": "resolved", "details": "No horizontal overflow.", "media": ["desktop"]}],
  "media": [{"id": "desktop", "group": "Navigation", "kind": "image", "path": "screenshots/desktop.png", "caption": "1440px — navigation after keyboard activation", "context": "The selected filter and first item are visible."}],
  "limitations": ["Safari and physical mobile devices not tested."],
  "reproduction": ["Record exact fixture, build, serve, and capture commands here."],
  "attachments": ["results.json"]
}
```

Optional `attachments` contains local evidence such as raw accessibility results,
fixture definitions, or feature-specific reproduction scripts. Assets must be
existing nonempty files within the manifest directory, including after symlink
resolution. Absolute paths, parent traversal, backslashes, and remote URLs are
rejected. Images support PNG/JPEG/GIF/WebP; videos support WebM/MP4/Ogg.

The renderer copies only referenced assets beneath `evidence/`, rewrites their
paths in the delivered manifest, and embeds all styling in the HTML. Videos and
images remain relatively linked local files (not base64 payloads). The gallery
needs no server, CDN, JavaScript, or internet connection. The ZIP contains the
complete pack with the same layout. Rendering a delivered manifest again is
supported; output directories must always be new.

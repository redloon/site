# Repository guidance

- This is Hugo with a customized `themes/hugo-goa/`; check root `CLAUDE.md` and
  `agent-docs/CLAUDE.md` for environment and validation details.
- Use the configured Hugo version from `mise.toml` through `mise` when available.
  Discover installed binaries; never assume a prior session's absolute tool paths.
- `make validate` builds production output and checks internal links. Stop a Hugo
  server writing to that output first. For isolated previews, use a separate
  destination and `python3 scripts/check-links.py <preview-directory>`.
- Build synthetic copies with Hugo's `--contentDir` and `--destination`; explicitly
  test builds with and without drafts and future content. Do not change production
  frontmatter to make test fixtures visible.
- Use `make screenshot` for ad-hoc captures. A feature-specific browser script is
  appropriate for assertions, framing, and video; retain it as review evidence,
  not as a general harness bundled into this skill.
- CDN styling/fonts can fail in sandbox browsers. Check loaded styles and fonts;
  if caching assets in the isolated preview, record replacements and disclose
  that this verifies rendering, not production CDN availability.
- `tmp/` is ignored. Keep runs under `tmp/visual-qa/`, preserve previous packs,
  and lint only relevant Markdown rather than fixing unrelated content.

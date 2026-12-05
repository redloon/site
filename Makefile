.PHONY: build validate lint lint-fix snapshot diff-snapshot clean setup serve serve-drafts tina screenshot pr-screenshots list-events qa-review

# Prefer local binaries: repo's hugo/ dir and node_modules/.bin take precedence over system PATH.
# This lets make targets work without requiring mise or system-installed tools.
export PATH := $(PWD)/hugo:$(PWD)/node_modules/.bin:$(PATH)

# Install all language runtimes (via mise) and Node dependencies
setup:
	mise install
	npm install

# Render an isolated QA manifest into a new portable review directory.
qa-review:
	@test -n "$(MANIFEST)" || (echo "Usage: make qa-review MANIFEST=tmp/visual-qa/<run>/manifest.json [OUT=...]" && exit 1)
	python3 .agents/skills/visual-qa-review/scripts/render_review.py "$(MANIFEST)" $(if $(OUT),--output "$(OUT)")

build:
	hugo --gc --minify --printPathWarnings

# Build then check all internal links in the generated output
# Always cleans first so stale HTML from moved/deleted content doesn't cause false positives.
validate: clean build
	python3 scripts/check-links.py

# Lint markdown content (uses .markdownlint.json config)
lint:
	npx markdownlint-cli "content/**/*.md"

# Auto-fix markdown style issues on changed files only (run after editing in Tina, which uses different defaults)
# Fixes: * bullets → -, * emphasis → _, and list indentation
# Also used by git-hooks/pre-commit — see that file to activate it.
lint-fix:
	@changed=$$( ( git diff --name-only HEAD -- content/; git ls-files --others --exclude-standard -- content/ ) | grep '\.md$$'); \
	if [ -z "$$changed" ]; then echo "No changed markdown files to fix."; else echo "$$changed" | xargs npx markdownlint-cli --fix; fi

# Save a copy of the current build for later diffing.
# Use before a risky change (library upgrade, CSS refactor), then run diff-snapshot after.
snapshot:
	rm -rf public-snapshot
	cp -r public public-snapshot
	@echo "Snapshot saved. Make your changes, then run 'make diff-snapshot'."

# Rebuild and show which HTML files changed vs the snapshot
diff-snapshot: build
	@test -d public-snapshot || (echo "No snapshot found — run 'make snapshot' first." && exit 1)
	@diff -r --brief public-snapshot/ public/ || true

# Remove all generated output for a clean build
clean:
	rm -rf public public-snapshot resources/_gen

serve:
	hugo server -b http://localhost:1313

serve-drafts:
	hugo server -D -b http://localhost:1313

tina:
	npx tinacms dev -c "hugo server -b http://localhost:1313"

# Take a screenshot. Requires 'make serve' running in another terminal.
# Usage: make screenshot URL=http://localhost:1313 [OUT=tmp/screenshot.png]
screenshot:
	@test -n "$(URL)" || (echo "Usage: make screenshot URL=http://localhost:1313 [OUT=tmp/screenshot.png]" && exit 1)
	mise exec -- bash scripts/playwright-screenshot.sh "$(URL)" "$(or $(OUT),tmp/screenshot.png)"

# Take homepage + a blog post screenshot for PR descriptions.
# Requires 'make serve' running in another terminal.
# Blog post URL can be overridden: make pr-screenshots POST=http://localhost:1313/blog/your-post/
# Print all event page URLs with their hash keys for local dev access
list-events:
	@echo ""
	@find content/events -name "*.md" ! -name "_index.md" | sort | while read f; do \
		title=$$(grep '^title' "$$f" | sed 's/title = "\(.*\)"/\1/'); \
		key=$$(grep '^event_key' "$$f" | sed 's/event_key = "\(.*\)"/\1/'); \
		slug=$$(basename "$$f" .md); \
		printf "  %-32s http://localhost:1313/events/%s/#%s\n" "$$title" "$$slug" "$$key"; \
	done
	@echo ""

pr-screenshots:
	mise exec -- bash scripts/playwright-screenshot.sh "http://localhost:1313" "tmp/pr-homepage.png"
	mise exec -- bash scripts/playwright-screenshot.sh "$(or $(POST),http://localhost:1313/blog/)" "tmp/pr-blog.png"
	@echo "Screenshots saved: tmp/pr-homepage.png and tmp/pr-blog.png"

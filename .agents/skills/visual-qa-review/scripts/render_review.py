#!/usr/bin/env python3
"""Render a portable, local visual review pack using only the standard library."""

import argparse
import html
import json
from pathlib import Path, PurePosixPath
import shutil
import tempfile
from urllib.parse import quote
import zipfile


def text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected nonempty text")
    return value


def asset(root, value):
    text(value)
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or "\\" in value or ":" in value:
        raise ValueError(f"Unsafe asset path: {value}")
    source = (root / path).resolve()
    if not source.is_relative_to(root) or not source.is_file() or not source.stat().st_size:
        raise ValueError(f"Missing, empty, or unsafe asset: {value}")
    return source


def validate(manifest, root):
    for field in ("title", "summary"):
        text(manifest[field])
    for field in ("checks", "findings", "media", "limitations", "reproduction", "attachments"):
        if not isinstance(manifest.get(field, []), list):
            raise ValueError(f"{field} must be a list")
        if field != "attachments" and field not in manifest:
            raise ValueError(f"Missing {field}")
    media_ids = set()
    assets = {}
    extensions = {"image": {".png", ".jpg", ".jpeg", ".gif", ".webp"},
                  "video": {".webm", ".mp4", ".ogg"}}
    for item in manifest["media"]:
        for field in ("id", "group", "caption", "context"):
            text(item[field])
        if item["id"] in media_ids:
            raise ValueError("Duplicate media ID")
        media_ids.add(item["id"])
        source = asset(root, item["path"])
        if source.suffix.lower() not in extensions.get(item["kind"], set()):
            raise ValueError("Unsupported media kind or extension")
        assets[item["path"]] = source
    finding_ids = set()
    for finding in manifest["findings"]:
        for field in ("id", "title", "details"):
            text(finding[field])
        if finding["id"] in finding_ids or finding["status"] not in {"open", "resolved", "unrelated"}:
            raise ValueError("Invalid finding ID or status")
        finding_ids.add(finding["id"])
        if not isinstance(finding["media"], list) or not set(finding["media"]) <= media_ids:
            raise ValueError("Unknown finding media reference")
    for check in manifest["checks"]:
        text(check["name"])
        text(check["details"])
        if check["status"] not in {"pass", "fail", "untested"}:
            raise ValueError("Invalid check status")
    for field in ("limitations", "reproduction"):
        for value in manifest[field]:
            text(value)
    for value in manifest.get("attachments", []):
        assets[value] = asset(root, value)
    return assets


def escape(value):
    return html.escape(str(value), quote=True)


def link(path):
    return escape(quote(path, safe="/"))


def finding_html(finding):
    return (f'<aside><strong>{escape(finding["id"])} — {escape(finding["title"])}</strong>'
            f' <span>({escape(finding["status"])})</span><p>{escape(finding["details"])}</p></aside>')


def gallery(manifest):
    parts = [f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
             f'<meta name="viewport" content="width=device-width,initial-scale=1">'
             f'<title>{escape(manifest["title"])}</title><style>'
             'body{font:16px/1.5 system-ui,sans-serif;margin:0 auto;padding:24px;max-width:1100px;color:#18232d;background:#f5f7f9}'
             'a{color:#164d86;text-decoration:underline}figure,aside{margin:16px 0;padding:16px;background:white;border:1px solid #cdd6df;border-radius:6px}'
             'img,video{display:block;max-width:100%;max-height:80vh;margin:12px auto;background:#e8edf1}'
             'figcaption{font-weight:600}p,li{overflow-wrap:anywhere;white-space:pre-wrap}'
             'table{border-collapse:collapse;width:100%}th,td{text-align:left;border-bottom:1px solid #cdd6df;padding:8px;overflow-wrap:anywhere}'
             'th:nth-child(2),td:nth-child(2){white-space:nowrap;width:8ch}td:nth-child(2){font-weight:600}'
             'pre{white-space:pre-wrap;overflow-wrap:anywhere}h2{margin-top:36px}</style></head><body>'
             f'<h1>{escape(manifest["title"])}</h1><p>{escape(manifest["summary"])}</p>'
             '<nav><a href="#media">Screenshots &amp; videos</a> · <a href="#findings">Findings</a> · <a href="#checks">Checks</a> · '
             '<a href="REPORT.md">Markdown report</a> · <a href="manifest.json">Manifest</a></nav><h2 id="checks">Checks</h2>'
             '<table><thead><tr><th scope="col">Check</th><th scope="col">Status</th><th scope="col">Observed result</th></tr></thead><tbody>']
    for check in manifest["checks"]:
        parts.append('<tr>' + ''.join(f'<td>{escape(check[field])}</td>' for field in ("name", "status", "details")) + '</tr>')
    parts.append('</tbody></table><h2 id="findings">Findings</h2>')
    parts.extend(finding_html(finding) for finding in manifest["findings"])
    if not manifest["findings"]:
        parts.append('<p>No findings recorded.</p>')
    parts.append('<h2 id="media">Visual evidence</h2>')
    groups = dict.fromkeys(item["group"] for item in manifest["media"])
    for group in groups:
        parts.append(f'<section><h2>{escape(group)}</h2>')
        for item in manifest["media"]:
            if item["group"] != group:
                continue
            url = link(item["path"])
            parts.append(f'<figure><figcaption>{escape(item["caption"])}</figcaption><p>{escape(item["context"])}</p>')
            if item["kind"] == "image":
                parts.append(f'<a href="{url}"><img src="{url}" alt="{escape(item["caption"])}" loading="lazy"></a>')
            else:
                parts.append(f'<video controls playsinline preload="metadata" src="{url}">Video playback unavailable.</video>')
            parts.append(f'<p><a href="{url}">Open full-resolution {escape(item["kind"])}</a></p>')
            parts.extend(finding_html(finding) for finding in manifest["findings"] if item["id"] in finding["media"])
            parts.append('</figure>')
        parts.append('</section>')
    for field in ("limitations", "reproduction"):
        parts.append(f'<h2>{field.title()}</h2><ul>')
        parts.extend(f'<li>{escape(value)}</li>' for value in manifest[field])
        parts.append('</ul>')
    parts.append('<h2>Evidence attachments</h2><ul>')
    parts.extend(f'<li><a href="{link(value)}">{escape(value)}</a></li>' for value in manifest.get("attachments", []))
    return '\n'.join(parts) + '</ul></body></html>\n'


def markdown(manifest):
    def plain(value):
        return escape(value).replace("\\", "\\\\").replace("\n", " ").replace("*", "\\*").replace("[", "\\[").replace("]", "\\]").replace("`", "\\`").replace("_", "\\_")

    lines = [f'# {plain(manifest["title"])}', '', plain(manifest["summary"]), '', '[Open the complete visual gallery](gallery.html)', '', '## Checks', '']
    lines.extend(f'- {check["status"].upper()}: {plain(check["name"])} — {plain(check["details"])}' for check in manifest["checks"])
    lines.extend(['', '## Findings', ''])
    lines.extend(f'- {plain(finding["id"])} ({finding["status"]}): {plain(finding["title"])} — {plain(finding["details"])}; evidence: {plain(", ".join(finding["media"]))}' for finding in manifest["findings"])
    lines.extend(['', '## Media', ''])
    lines.extend(f'- [{plain(item["caption"])}]({quote(item["path"], safe="/")}) — {plain(item["context"])}' for item in manifest["media"])
    for field in ("limitations", "reproduction"):
        lines.extend(['', f'## {field.title()}', ''])
        lines.extend(f'- {plain(value)}' for value in manifest[field])
    return '\n'.join(line.rstrip() for line in lines) + '\n'


def render(manifest_path, output):
    manifest_path = Path(manifest_path).resolve()
    root = manifest_path.parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets = validate(manifest, root)
    output = Path(output).resolve()
    if output.exists():
        raise ValueError(f"Output already exists; preserve it or choose a new directory: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".review-") as temporary:
        staging = Path(temporary) / "pack"
        staging.mkdir()
        paths = {}
        for index, (original, source) in enumerate(assets.items()):
            relative = f'evidence/{index:03d}-{source.name}'
            target = staging / relative
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(source, target)
            paths[original] = relative
        for item in manifest["media"]:
            item["path"] = paths[item["path"]]
        manifest["attachments"] = [paths[value] for value in manifest.get("attachments", [])]
        (staging / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding="utf-8")
        (staging / "gallery.html").write_text(gallery(manifest), encoding="utf-8")
        (staging / "REPORT.md").write_text(markdown(manifest), encoding="utf-8")
        files = sorted(staging.rglob("*"))
        with zipfile.ZipFile(staging / "review-pack.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for path in files:
                if path.is_file():
                    archive.write(path, path.relative_to(staging))
        staging.rename(output)
    return output / "gallery.html"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    try:
        result = render(arguments.manifest, arguments.output or arguments.manifest.parent / "review")
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"Review pack error: {error}\n")
    print(result)


if __name__ == "__main__":
    main()

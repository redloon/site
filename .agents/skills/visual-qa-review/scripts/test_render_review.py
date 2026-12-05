import copy
from html.parser import HTMLParser
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import unquote
import zipfile

from render_review import render


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        self.paths.extend(value for key, value in attrs if key in {"src", "href"})
        self.ids.update(value for key, value in attrs if key == "id")


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / 'shot & "test".png').write_bytes(b"synthetic test image")
        (self.root / "clip.webm").write_bytes(b"synthetic test video")
        (self.root / "checks.json").write_text("{}")
        self.manifest = {
            "title": "Test review", "summary": "Synthetic isolated renderer test",
            "checks": [{"name": "Test", "status": "pass", "details": "Observed result"}],
            "findings": [{"id": "F1", "title": "Escaping", "status": "resolved",
                          "details": "Evidence <must> be escaped", "media": ["shot"]}],
            "media": [{"id": "shot", "group": "Before / after", "kind": "image",
                       "path": 'shot & "test".png', "caption": '<script>alert("x")</script> & more',
                       "context": "320px synthetic context"},
                      {"id": "video", "group": "Walkthrough", "kind": "video",
                       "path": "clip.webm", "caption": "Desktop", "context": "Recorded interaction"}],
            "limitations": ["Not a media decoder test"], "reproduction": ["Run unittest"],
            "attachments": ["checks.json"],
        }

    def run_render(self, manifest=None, name="pack"):
        source = self.root / "manifest.json"
        source.write_text(json.dumps(manifest or self.manifest))
        return render(source, self.root / name)

    def test_portable_links_escaping_zip_and_rerender(self):
        gallery = self.run_render()
        markup = gallery.read_text()
        self.assertNotIn('<script>', markup)
        self.assertIn('&lt;script&gt;', markup)
        self.assertIn('<video controls playsinline', markup)
        self.assertIn('Evidence &lt;must&gt; be escaped', markup)
        links = Links()
        links.feed(markup)
        for value in links.paths:
            if value.startswith('#'):
                self.assertIn(value[1:], links.ids)
                continue
            self.assertTrue((gallery.parent / unquote(value)).is_file(), value)
        with zipfile.ZipFile(gallery.parent / "review-pack.zip") as archive:
            self.assertIsNone(archive.testzip())
            self.assertIn("gallery.html", archive.namelist())
            self.assertNotIn("review-pack.zip", archive.namelist())
            self.assertFalse(any(Path(value).is_absolute() or ".." in Path(value).parts for value in archive.namelist()))
            extracted = self.root / "extracted"
            archive.extractall(extracted)
            for value in links.paths:
                if value.startswith('#'):
                    continue
                self.assertTrue((extracted / unquote(value)).is_file(), value)
        render(gallery.parent / "manifest.json", self.root / "repack")
        self.assertTrue((self.root / "repack/gallery.html").exists())

    def test_missing_empty_and_unsafe_media(self):
        (self.root / "empty.png").touch()
        for value in ("missing.png", "empty.png", "../outside.png", "/etc/passwd", "https://example.com/x.png", "nested\\x.png"):
            with self.subTest(value=value):
                manifest = copy.deepcopy(self.manifest)
                manifest["media"][0]["path"] = value
                with self.assertRaises(ValueError):
                    self.run_render(manifest)
                self.assertFalse((self.root / "pack").exists())

    def test_symlink_escape(self):
        (self.root / "escape.png").symlink_to("/etc/passwd")
        self.manifest["media"][0]["path"] = "escape.png"
        with self.assertRaises(ValueError):
            self.run_render()

    def test_invalid_references_statuses_and_duplicate_ids(self):
        for mutate in (
            lambda data: data["findings"][0].update(media=["unknown"]),
            lambda data: data["media"][1].update(id="shot"),
            lambda data: data["checks"][0].update(status="maybe"),
            lambda data: data["media"][0].update(kind="html"),
            lambda data: data["findings"].append(data["findings"][0]),
        ):
            manifest = copy.deepcopy(self.manifest)
            mutate(manifest)
            with self.assertRaises(ValueError):
                self.run_render(manifest)

    def test_preserves_existing_output(self):
        self.manifest['findings'][0]['media'] = []
        gallery = self.run_render()
        report_lines = (gallery.parent / 'REPORT.md').read_text().splitlines()
        self.assertTrue(all(line == line.rstrip() for line in report_lines))
        original = gallery.read_bytes()
        with self.assertRaises(ValueError):
            self.run_render()
        self.assertEqual(gallery.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()

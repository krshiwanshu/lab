"""Check the authoring contract, draft boundaries, and GitHub Pages routing."""

from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from blog import Blog
from new_post import create_post


class PublishingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copy2(ROOT / "blog.yml", self.root / "blog.yml")
        shutil.copytree(ROOT / "templates", self.root / "templates")
        shutil.copytree(ROOT / "content" / "_templates", self.root / "content" / "_templates")
        (self.root / "assets").mkdir()
        for name in ("styles.css", "site.js", "blog.css", "blog.js"):
            shutil.copy2(ROOT / "assets" / name, self.root / "assets" / name)

    def note(self, slug="first-note", title="A decision worth remembering", body="## Context\n\nMeasured evidence.", **meta):
        path = self.root / "content" / "techblog" / "spoton" / f"{slug}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        fields = {"date": "2026-12-06", "summary": "Why this decision mattered.",
                  "tags": ["Reliability"], "status": "published", **meta}
        path.write_text("---\n" + yaml.safe_dump(fields) + f"---\n# {title}\n\n{body}\n", encoding="utf-8")
        return path

    def test_heading_drives_titles_and_filename_keeps_url_stable(self):
        source = self.note(title="Locks < retries & recovery")
        pages = Blog(root=self.root).pages()
        route = "techblog/spoton/first-note/index.html"
        self.assertIn("<h1>Locks &lt; retries &amp; recovery</h1>", pages[route])
        self.assertIn("Locks &lt; retries &amp; recovery", pages["techblog/index.html"])
        self.assertIn('href="/lab/techblog/spoton/first-note/"', pages["techblog/spoton/index.html"])
        source.write_text(source.read_text().replace("Locks < retries & recovery", "A clearer title"))
        self.assertIn("<h1>A clearer title</h1>", Blog(root=self.root).pages()[route])

    def test_drafts_never_reach_production_pages_or_feed(self):
        self.note()
        self.note(slug="private-draft", title="Unfinished idea", status="draft", summary="")
        production = Blog(root=self.root).pages()
        self.assertNotIn("techblog/spoton/private-draft/index.html", production)
        self.assertNotIn("Unfinished idea", "".join(production.values()))
        preview = Blog(root=self.root, drafts=True).pages()
        self.assertIn("Local draft", preview["techblog/spoton/private-draft/index.html"])
        self.assertIn('content="noindex, nofollow"', preview["techblog/spoton/private-draft/index.html"])
        self.assertNotIn("Unfinished idea", preview["techblog/feed.xml"])
        entries = ET.fromstring(preview["techblog/feed.xml"]).findall("{http://www.w3.org/2005/Atom}entry")
        self.assertEqual(len(entries), 1)

    def test_links_and_assets_work_at_root_and_project_subpath(self):
        self.note(slug="target")
        self.note(body="## Links\n\n[Related](target.md#context)\n\n![Flow](/assets/flow.svg)")
        for base in ("", "/lab"):
            with self.subTest(base=base):
                pages = Blog(root=self.root, base_path=base).pages()
                html = pages["techblog/spoton/first-note/index.html"]
                self.assertIn(f'href="{base}/techblog/spoton/target/#context"', html)
                self.assertIn(f'src="{base}/assets/flow.svg"', html)
                self.assertIn(f'href="{base}/assets/blog.css?v=', html)
                self.assertIn(f'href="{base}/techblog/spoton/"', pages["techblog/Spoton/index.html"])

    def test_published_note_cannot_link_to_unpublished_or_missing_markdown(self):
        self.note(body="## Context\n\n[Work in progress](pending.md)")
        self.note(slug="pending", status="draft")
        with self.assertRaisesRegex(ValueError, "missing or unpublished post"):
            Blog(root=self.root)
        self.assertEqual(len(Blog(root=self.root, drafts=True).posts), 2)

    def test_code_comments_are_not_mistaken_for_extra_page_titles(self):
        self.note(body="## Example\n\n```python\n# A Python comment\nlimit = 8\n```\n\n| Choice | Cost |\n| --- | --- |\n| Queue | Waiting |")
        html = Blog(root=self.root).pages()["techblog/spoton/first-note/index.html"]
        self.assertIn("# A Python comment", html)
        self.assertIn('tabindex="0" aria-label="Code example"', html)
        self.assertIn('aria-label="Scrollable comparison table"', html)
        self.assertIn('href="#example"', html)

    def test_incomplete_published_notes_fail_with_actionable_errors(self):
        cases = [
            ({"summary": ""}, "need a summary"),
            ({"date": "yesterday"}, "date must be YYYY-MM-DD"),
            ({"updated": "2025-12-06"}, "updated cannot precede date"),
            ({"tags": "Reliability"}, "tags must be a list"),
            ({"status": "public"}, "status must be draft or published"),
            ({"body": "# Another title"}, "only one # title"),
            ({"body": "<!-- TODO -->"}, "need article content"),
        ]
        for fields, error in cases:
            with self.subTest(fields=fields):
                self.note(**fields)
                with self.assertRaisesRegex(ValueError, error):
                    Blog(root=self.root)

    def test_new_notes_start_as_drafts_and_cannot_overwrite_existing_work(self):
        path = create_post("projects", "Learning about queues", template="learning", root=self.root)
        original = path.read_text()
        self.assertEqual(path.name, "learning-about-queues.md")
        self.assertIn("## The experiment", original)
        self.assertEqual(len(Blog(root=self.root).posts), 0)
        self.assertEqual(len(Blog(root=self.root, drafts=True).posts), 1)
        with self.assertRaises(FileExistsError):
            create_post("projects", "Learning about queues", root=self.root)
        self.assertEqual(path.read_text(), original)

    def test_repository_content_renders_all_requested_collections(self):
        site = Blog()
        pages = site.pages()
        for collection in ("spoton", "nadis", "projects"):
            self.assertIn(f"techblog/{collection}/index.html", pages)
        self.assertIn("techblog/index.html", pages)
        self.assertTrue(site.posts)
        for post in site.posts:
            self.assertIn(post.route + "index.html", pages)
        ET.fromstring(pages["techblog/feed.xml"])


if __name__ == "__main__":
    unittest.main()

"""Markdown content model and shared rendering for static builds and local preview."""

from dataclasses import dataclass
from datetime import date, datetime
from hashlib import sha256
from pathlib import Path
import math
import re
from urllib.parse import urlsplit, urlunsplit
from xml.etree import ElementTree as ET

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
import markdown
from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor
import yaml

ROOT = Path(__file__).resolve().parent.parent
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


def content_date(value, source, field="date"):
    if isinstance(value, datetime):
        raise ValueError(f"{source}: {field} must be YYYY-MM-DD, without a time")
    try:
        return value if isinstance(value, date) else date.fromisoformat(str(value))
    except ValueError as error:
        raise ValueError(f"{source}: {field} must be YYYY-MM-DD") from error


@dataclass
class Post:
    source: Path
    collection: str
    slug: str
    title: str
    summary: str
    date: date
    updated: date
    tags: list[str]
    kind: str
    draft: bool
    body: str
    html: str = ""
    toc: str = ""
    minutes: int = 1
    url: str = ""

    @property
    def route(self):
        return f"techblog/{self.collection}/{self.slug}/"


class ContentLinks(Treeprocessor):
    def __init__(self, md, site, post):
        super().__init__(md)
        self.site, self.post = site, post

    def run(self, root):
        if root.find(".//h1") is not None:
            raise ValueError(f"{self.post.source}: use ## for sections; only one # title is allowed")
        for element in root.iter():
            if element.tag == "table":
                element.set("tabindex", "0")
                element.set("aria-label", "Scrollable comparison table")
            key = "href" if element.tag == "a" else "src" if element.tag == "img" else None
            if not key or key not in element.attrib:
                continue
            link = urlsplit(element.get(key))
            if link.scheme or link.netloc or not link.path:
                continue
            if link.path.endswith(".md"):
                target = (self.post.source.parent / link.path).resolve()
                linked = self.site.posts_by_source.get(target)
                if linked is None:
                    raise ValueError(f"{self.post.source}: link to missing or unpublished post {link.path}")
                path = linked.url
            elif link.path.startswith("/"):
                path = self.site.url(link.path)
            else:
                continue
            element.set(key, urlunsplit(("", "", path, link.query, link.fragment)))


class ContentLinkExtension(Extension):
    def __init__(self, site, post):
        self.site, self.post = site, post
        super().__init__()

    def extendMarkdown(self, md):
        md.treeprocessors.register(ContentLinks(md, self.site, self.post), "content_links", 5)


class Blog:
    def __init__(self, root=ROOT, base_path=None, drafts=False):
        self.root = Path(root).resolve()
        self.content = self.root / "content" / "techblog"
        self.config = yaml.safe_load((self.root / "blog.yml").read_text(encoding="utf-8"))
        self.site_url = self.config["site_url"].rstrip("/")
        self.base_path = (urlsplit(self.site_url).path if base_path is None else base_path).rstrip("/")
        self.collections = self.config["collections"]
        for slug, collection in self.collections.items():
            if not SLUG.fullmatch(slug):
                raise ValueError(f"Invalid collection slug: {slug}")
            if collection["color"] not in {"slate", "teal", "ochre", "plum"}:
                raise ValueError(f"Invalid collection color: {slug}")
        self.env = Environment(
            loader=FileSystemLoader(self.root / "templates" / "techblog"),
            autoescape=select_autoescape(["html", "xml"]),
            undefined=StrictUndefined,
        )
        self.env.globals.update(url=self.url, asset=self.asset, config=self.config)
        self.posts = []
        for source in sorted(self.content.glob("*/*.md")):
            collection = source.parent.name
            if collection not in self.collections:
                raise ValueError(f"{source}: add '{collection}' to blog.yml collections")
            post = self.read_post(source, collection, drafts)
            if post:
                post.url = self.url(post.route)
                self.posts.append(post)
        self.posts.sort(key=lambda post: (post.date, post.slug), reverse=True)
        self.posts_by_source = {post.source.resolve(): post for post in self.posts}
        for post in self.posts:
            converter = markdown.Markdown(
                extensions=["extra", "toc", "sane_lists", ContentLinkExtension(self, post)],
                extension_configs={"toc": {"permalink": False, "toc_depth": "2-3"}},
            )
            post.html = converter.convert(post.body).replace(
                "<pre>", '<pre tabindex="0" aria-label="Code example">'
            )
            post.toc = converter.toc if converter.toc_tokens else ""
            words = re.findall(r"\b[\w'-]+\b", re.sub(r"<[^>]+>", " ", post.html))
            post.minutes = max(1, math.ceil(len(words) / 220))

    def url(self, path=""):
        return f"{self.base_path}/{path.lstrip('/')}"

    def asset(self, name):
        digest = sha256((self.root / "assets" / name).read_bytes()).hexdigest()[:10]
        return f"{self.url('assets/' + name)}?v={digest}"

    def read_post(self, source, collection, drafts):
        match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", source.read_text(encoding="utf-8").replace("\r\n", "\n"), re.S)
        if not match:
            raise ValueError(f"{source}: start with YAML front matter between --- lines")
        try:
            meta = yaml.safe_load(match[1])
        except yaml.YAMLError as error:
            raise ValueError(f"{source}: invalid YAML front matter: {error}") from error
        if not isinstance(meta, dict):
            raise ValueError(f"{source}: front matter must be a mapping")
        status = meta.get("status", "draft")
        if status not in {"draft", "published"}:
            raise ValueError(f"{source}: status must be draft or published")
        if status == "draft" and not drafts:
            return None
        body = match[2].lstrip()
        heading = re.match(r"# ([^\n]+)\n", body)
        if not heading:
            raise ValueError(f"{source}: the first body line must be '# Your title'")
        body = body[heading.end():].lstrip()
        if not heading[1].strip():
            raise ValueError(f"{source}: the title cannot be empty")
        if not SLUG.fullmatch(source.stem):
            raise ValueError(f"{source}: use a lowercase kebab-case filename")
        summary = meta.get("summary", "")
        if not isinstance(summary, str) or (status == "published" and not summary.strip()):
            raise ValueError(f"{source}: published posts need a summary")
        if status == "published" and not re.sub(r"<!--.*?-->", "", body, flags=re.S).strip():
            raise ValueError(f"{source}: published posts need article content")
        tags = meta.get("tags", [])
        if not isinstance(tags, list) or not all(isinstance(tag, str) and tag.strip() for tag in tags):
            raise ValueError(f"{source}: tags must be a list of nonempty strings")
        published = content_date(meta.get("date"), source)
        updated = content_date(meta.get("updated", published), source, "updated")
        if updated < published:
            raise ValueError(f"{source}: updated cannot precede date")
        kind = meta.get("kind", "Engineering note")
        if not isinstance(kind, str) or not kind.strip():
            raise ValueError(f"{source}: kind must be a nonempty string")
        return Post(source, collection, source.stem, heading[1].strip(), summary.strip(), published,
                    updated, tags, kind, status == "draft", body)

    def pages(self):
        pages = {}
        groups = [dict(value, slug=key, url=self.url(f"techblog/{key}/"),
                       count=sum(post.collection == key for post in self.posts))
                  for key, value in self.collections.items()]
        common = {"groups": groups, "year": date.today().year}
        for collection in [None, *self.collections]:
            posts = [post for post in self.posts if collection is None or post.collection == collection]
            route = "techblog/" if collection is None else f"techblog/{collection}/"
            group = None if collection is None else self.collections[collection]
            title = self.config["title"] if group is None else f"{group['title']} · {self.config['title']}"
            description = ("Engineering decisions, implementation notes, and lessons from building software."
                           if group is None else group["description"])
            pages[route + "index.html"] = self.env.get_template("index.html").render(
                **common, posts=posts, active=collection, group=group, title=title,
                description=description, canonical=f"{self.site_url}/{route}", noindex=False,
            )
        for post in self.posts:
            related = [other for other in self.posts if other != post and other.collection == post.collection][:2]
            pages[post.route + "index.html"] = self.env.get_template("post.html").render(
                **common, post=post, related=related, active=post.collection,
                group=self.collections[post.collection], title=post.title, description=post.summary,
                canonical=f"{self.site_url}/{post.route}", noindex=post.draft,
            )
        # GitHub Pages is case-sensitive. Preserve the requested mixed-case entry URLs.
        if "spoton" in self.collections:
            for alias in ("Spoton", "SpotOn"):
                pages[f"techblog/{alias}/index.html"] = self.env.get_template("redirect.html").render(
                    target=self.url("techblog/spoton/")
                )
        pages["techblog/feed.xml"] = self.feed()
        return pages

    def feed(self):
        namespace = "http://www.w3.org/2005/Atom"
        ET.register_namespace("", namespace)
        feed = ET.Element(f"{{{namespace}}}feed")
        def add(parent, name, value):
            ET.SubElement(parent, f"{{{namespace}}}{name}").text = value
        add(feed, "title", self.config["title"] + " · " + self.config["author"])
        add(feed, "id", self.site_url + "/techblog/")
        published = [post for post in self.posts if not post.draft]
        updated = max((post.updated for post in published), default=date.today())
        add(feed, "updated", updated.isoformat() + "T00:00:00Z")
        ET.SubElement(feed, f"{{{namespace}}}link", href=self.site_url + "/techblog/feed.xml", rel="self")
        ET.SubElement(feed, f"{{{namespace}}}link", href=self.site_url + "/techblog/")
        author = ET.SubElement(feed, f"{{{namespace}}}author")
        add(author, "name", self.config["author"])
        for post in published:
            entry = ET.SubElement(feed, f"{{{namespace}}}entry")
            add(entry, "title", post.title)
            add(entry, "id", self.site_url + "/" + post.route)
            add(entry, "updated", post.updated.isoformat() + "T00:00:00Z")
            add(entry, "summary", post.summary)
            ET.SubElement(entry, f"{{{namespace}}}link", href=self.site_url + "/" + post.route)
        return ET.tostring(feed, encoding="unicode", xml_declaration=True)

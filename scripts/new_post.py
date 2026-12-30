"""Create a Markdown draft with a stable filename and an engineering writing template."""

import argparse
from datetime import date
from pathlib import Path
import re
import unicodedata

import yaml

ROOT = Path(__file__).resolve().parent.parent


def create_post(collection, title, template="decision", root=ROOT):
    root = Path(root)
    config = yaml.safe_load((root / "blog.yml").read_text(encoding="utf-8"))
    if collection not in config["collections"]:
        raise ValueError(f"Choose a collection from: {', '.join(config['collections'])}")
    if not title.strip() or "\n" in title or "\r" in title:
        raise ValueError("Use a nonempty, single-line title")
    normalized = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")
    if not slug:
        raise ValueError("The title must contain letters or numbers for its URL")
    if template not in {"decision", "learning"}:
        raise ValueError("Template must be decision or learning")
    path = root / "content" / "techblog" / collection / f"{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = {"date": date.today().isoformat(), "summary": "", "tags": [],
            "kind": "Engineering decision" if template == "decision" else "Learning note", "status": "draft"}
    body = (root / "content" / "_templates" / f"{template}.md").read_text(encoding="utf-8")
    with path.open("x", encoding="utf-8") as output:
        output.write("---\n" + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True) + "---\n# " + title.strip() + "\n\n" + body)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection")
    parser.add_argument("title")
    parser.add_argument("--template", choices=["decision", "learning"], default="decision")
    args = parser.parse_args()
    try:
        path = create_post(args.collection, args.title, args.template)
    except (ValueError, FileExistsError) as error:
        parser.exit(1, str(error) + "\n")
    print(f"Created draft: {path.relative_to(ROOT)}")
    print("Write the note and summary, then set status: published when ready.")

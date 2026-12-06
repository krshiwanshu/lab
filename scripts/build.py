"""Copy public files for GitHub Pages deployment. Not required for local preview."""

from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "_site"
PUBLIC_FILES = ("index.html",)
PUBLIC_DIRECTORIES = ("assets", "case-studies")


def build():
    for name in (*PUBLIC_FILES, *PUBLIC_DIRECTORIES):
        if not (ROOT / name).exists():
            raise FileNotFoundError(f"Required public asset is missing: {name}")

    if OUTPUT.is_symlink():
        raise ValueError("Build output must be a directory, not a symbolic link")
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()

    for name in PUBLIC_FILES:
        shutil.copy2(ROOT / name, OUTPUT / name)
    for name in PUBLIC_DIRECTORIES:
        shutil.copytree(ROOT / name, OUTPUT / name)
    (OUTPUT / ".nojekyll").touch()

    files = [path for path in OUTPUT.rglob("*") if path.is_file()]
    size = sum(path.stat().st_size for path in files)
    print(f"Packaged {len(files)} public files ({size / 1024:.0f} KiB) in {OUTPUT}")


if __name__ == "__main__":
    build()

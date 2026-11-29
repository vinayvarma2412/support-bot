"""Build the game support demo for GitHub Pages."""

import argparse
import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
CONFIG_MARKER = '<script id="pages-config" type="application/json">null</script>'


def build_pages(destination: Path, api_url: str) -> None:
    if api_url:
        url = urlsplit(api_url)
        if (
            url.scheme != "https" or not url.hostname or url.username or url.password
            or url.query or url.fragment
        ):
            raise ValueError("PAGES_SUPPORT_API_URL must be a public HTTPS base URL without credentials.")

    guide = {}
    for path in sorted((ROOT / "examples" / "least-count-rush" / "knowledge").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for section in re.split(r"(?m)^##[ \t]+", text)[1:]:
            heading, _, body = section.partition("\n")
            guide[heading.strip()] = body.strip()

    config = json.dumps({"apiUrl": api_url.rstrip("/"), "guide": guide}).replace("<", "\\u003c")
    page = (ROOT / "chat.html").read_text(encoding="utf-8")
    if page.count(CONFIG_MARKER) != 1:
        raise ValueError("chat.html must contain exactly one Pages configuration marker.")

    destination.mkdir(parents=True, exist_ok=True)
    (destination / "index.html").write_text(
        page.replace(CONFIG_MARKER, CONFIG_MARKER.replace("null", config)),
        encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    build_pages(args.destination, os.environ.get("PAGES_SUPPORT_API_URL", "").strip())

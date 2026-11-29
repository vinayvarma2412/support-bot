import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.build_pages import build_pages


class BuildPagesTest(unittest.TestCase):
    def test_page_contains_the_game_guide_and_optional_public_api_url(self):
        for api_url in ("", "https://api.example.com/support/"):
            with self.subTest(api_url=api_url), TemporaryDirectory() as directory:
                destination = Path(directory)
                build_pages(destination, api_url)

                self.assertEqual(list(destination.iterdir()), [destination / "index.html"])
                page = (destination / "index.html").read_text(encoding="utf-8")
                config = re.search(r'<script id="pages-config" type="application/json">(.*?)</script>', page)
                self.assertIsNotNone(config)
                data = json.loads(config.group(1))
                self.assertEqual(data["apiUrl"], api_url.rstrip("/"))
                self.assertIn("lowest hand score", data["guide"]["What is Least Count Rush?"])
                self.assertNotIn("OPENAI_API_KEY", page)

    def test_build_rejects_insecure_or_credentialed_api_urls(self):
        for url in ("http://api.example.com", "https://user:password@api.example.com"):
            with self.subTest(url=url), TemporaryDirectory() as directory:
                with self.assertRaises(ValueError):
                    build_pages(Path(directory), url)

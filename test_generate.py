import unittest
from unittest.mock import patch

from generate import collect, render, safe_url

CONFIG = {
    "projects": [{"name": "Orbita <Arcade>", "repository": "orbita-arcade",
                  "description": "Gry", "compatibility": "iOS", "status": "Beta"}]
}


class CatalogTest(unittest.TestCase):
    def test_missing_repository_does_not_invent_links(self):
        with patch("generate.github_get", return_value=None):
            projects = collect(CONFIG, "owner", True)
        self.assertNotIn("source_url", projects[0])
        self.assertIn("Orbita &lt;Arcade&gt;", render(CONFIG, projects))

    def test_prefers_stable_result_and_lists_downloads(self):
        beta = {"tag_name": "v4-beta", "prerelease": True, "html_url": "https://github.com/beta"}
        stable = {"tag_name": "v3", "prerelease": False, "html_url": "https://github.com/stable",
                  "assets": [{"name": "orbita.ipa", "browser_download_url": "https://github.com/example.ipa"}]}
        with patch("generate.github_get", side_effect=[{"id": 1}, [beta, stable]]):
            project, = collect(CONFIG, "owner", True)
        self.assertEqual(project["version"], "v3")
        self.assertEqual(project["downloads"][0]["name"], "orbita.ipa")

    def test_disallows_script_urls(self):
        self.assertEqual(safe_url("javascript:alert(1)"), "")


if __name__ == "__main__":
    unittest.main()

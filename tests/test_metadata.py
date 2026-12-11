import tempfile
import unittest
from pathlib import Path

from wp_plugin_mcp import metadata

MAIN = """<?php
/*
Plugin Name: Demo
Version: 2.0
Text Domain: demo
*/
add_action('init', 'start');
add_shortcode('demo_box', 'box');
function start() { __('Hi', 'other'); }
"""


class MetadataTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = temp.name
        (Path(temp.name) / "demo.php").write_text(MAIN)

    def test_headers(self):
        result = metadata.plugin_headers(self.path)
        self.assertEqual(result["headers"]["Version"], "2.0")
        self.assertIn("License", result["missing"])

    def test_readme(self):
        self.assertFalse(metadata.check_readme(self.path)["found"])
        (Path(self.path) / "readme.txt").write_text("Tags: a\nStable tag: 1.9\n")
        missing = metadata.check_readme(self.path)["missing"]
        self.assertIn("Contributors", missing)
        self.assertNotIn("Tags", missing)
        self.assertFalse(metadata.check_versions(self.path)["match"])

    def test_listings(self):
        self.assertEqual(metadata.list_hooks(self.path)[0]["name"], "init")
        self.assertEqual(metadata.list_shortcodes(self.path)[0]["name"], "demo_box")

    def test_text_domain(self):
        findings = metadata.check_text_domain(self.path)["findings"]
        self.assertEqual([f["domain"] for f in findings], ["other"])

    def test_stats(self):
        stats = metadata.plugin_stats(self.path)
        self.assertEqual((stats["files"], stats["functions"]), (1, 1))


if __name__ == "__main__":
    unittest.main()

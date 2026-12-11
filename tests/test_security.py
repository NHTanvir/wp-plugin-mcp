import json
import tempfile
import unittest
from pathlib import Path

from wp_plugin_mcp import protocol, security  # noqa: F401 (registers the tools)

# tool: (code it must report, code it must accept)
CASES = {
    "find_unsanitized_input": (
        "$a = $_GET['a'];", "$a = sanitize_text_field($_GET['a']);"),
    "find_unprepared_sql": (
        '$wpdb->query("DELETE FROM t WHERE id = $id");',
        '$wpdb->query($wpdb->prepare("DELETE FROM t WHERE id = %d", $id));'),
    "find_dangerous_functions": (
        "eval($x);", "$db->exec($x); maybe_unserialize($y);"),
    "find_open_rest_routes": (
        "register_rest_route('a/v1', '/x', array(\n'callback' => 'go'));",
        "register_rest_route('a/v1', '/x', array('permission_callback' => 'can'));"),
    "find_ajax_without_nonce": (
        "add_action('wp_ajax_go', 'go');",
        "add_action('wp_ajax_go', 'go'); check_ajax_referer('go');"),
    "check_direct_access": ("echo 1;", "defined('ABSPATH') || exit;"),
}


class SecurityTest(unittest.TestCase):
    def call(self, name, arguments):
        return protocol.handle({"id": 1, "method": "tools/call", "params": {
            "name": name, "arguments": arguments}})["result"]

    def findings(self, name, code):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.php").write_text("<?php\n" + code)
            return json.loads(self.call(name, {"path": folder})["content"][0]["text"])

    def test_reports_problems_and_accepts_safe_code(self):
        for name, (bad, good) in CASES.items():
            with self.subTest(name):
                self.assertEqual(len(self.findings(name, bad)), 1)
                self.assertEqual(self.findings(name, good), [])

    def test_errors_are_returned(self):
        for arguments in ({}, {"path": "/does/not/exist"}, {"path": 1}):
            self.assertTrue(self.call("check_direct_access", arguments)["isError"])


if __name__ == "__main__":
    unittest.main()

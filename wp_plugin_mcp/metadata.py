"""Tools for a plugin's metadata and structure."""

import re

from .files import PATH, header_field, header_text, php_files, plugin_root, read, search
from .protocol import tool

HEADERS = ("Plugin Name", "Version", "Description", "Author", "License",
           "Text Domain", "Requires at least", "Requires PHP")
README_FIELDS = ("Contributors", "Tags", "Tested up to", "Stable tag", "License")


def readme_text(path):
    readme = plugin_root(path) / "readme.txt"
    return read(readme) if readme.is_file() else None


@tool("Read the header of the main plugin file and list missing fields.", path=PATH)
def plugin_headers(path: str):
    file, text = header_text(path)
    values = {field: header_field(text, field) for field in HEADERS}
    return {"file": file,
            "headers": {field: value for field, value in values.items() if value},
            "missing": [field for field, value in values.items() if not value]}


@tool("Check readme.txt for the fields WordPress.org expects.", path=PATH)
def check_readme(path: str):
    text = readme_text(path)
    if text is None:
        return {"found": False, "missing": list(README_FIELDS)}
    return {"found": True,
            "missing": [f for f in README_FIELDS if not header_field(text, f)]}


@tool("Compare the plugin's Version header with the readme's Stable tag.", path=PATH)
def check_versions(path: str):
    version = header_field(header_text(path)[1], "Version")
    stable = header_field(readme_text(path) or "", "Stable tag")
    return {"version": version, "stable_tag": stable,
            "match": version is not None and version == stable}


@tool("List the actions and filters the plugin attaches to.", path=PATH)
def list_hooks(path: str):
    pattern = r"\badd_(action|filter)\s*\(\s*['\"]([^'\"]+)"
    return [{"type": match[1], "name": match[2], "file": file, "line": line}
            for file, line, match, _ in search(path, pattern)]


@tool("List the shortcodes the plugin registers.", path=PATH)
def list_shortcodes(path: str):
    pattern = r"\badd_shortcode\s*\(\s*['\"]([^'\"]+)"
    return [{"name": match[1], "file": file, "line": line}
            for file, line, match, _ in search(path, pattern)]


@tool("Find translation calls whose text domain differs from the header.", path=PATH)
def check_text_domain(path: str):
    expected = header_field(header_text(path)[1], "Text Domain") or plugin_root(path).name
    pattern = (r"\b(?:__|_e|esc_html__|esc_html_e|esc_attr__|esc_attr_e)\s*\(\s*"
               r"(['\"])(?:(?!\1).)*\1\s*,\s*['\"]([^'\"]+)")
    return {"expected": expected, "findings": [
        {"file": file, "line": line, "domain": match[2]}
        for file, line, match, _ in search(path, pattern) if match[2] != expected]}


@tool("Count the plugin's PHP files, lines, functions and classes.", path=PATH)
def plugin_stats(path: str):
    texts = [text for _, text in php_files(path)]
    return {
        "files": len(texts),
        "lines": sum(len(text.splitlines()) for text in texts),
        "functions": sum(len(re.findall(r"\bfunction\s+\w+\s*\(", t)) for t in texts),
        "classes": sum(len(re.findall(r"^\s*(?:(?:final|abstract)\s+)?class\s+\w+", t, re.M))
                       for t in texts),
    }

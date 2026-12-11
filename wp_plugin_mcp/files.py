"""Read-only helpers for walking a plugin folder."""

import re
from pathlib import Path

SKIP = {"vendor", "node_modules", ".git"}
PATH = "Path to the plugin folder"


def plugin_root(path):
    root = Path(path).expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Not a directory: {path}")
    return root


def read(file):
    return file.read_text(encoding="utf-8", errors="replace")


def php_files(path):
    """Yield (relative path, text) for each PHP file of the plugin."""
    root = plugin_root(path)
    for file in sorted(root.rglob("*.php")):
        relative = file.relative_to(root)
        if SKIP.intersection(relative.parts) or file.is_symlink() or not file.is_file():
            continue
        yield relative.as_posix(), read(file)


def search(path, pattern):
    """Yield (file, line number, match, line) for each match."""
    for name, text in php_files(path):
        for number, line in enumerate(text.splitlines(), 1):
            for match in re.finditer(pattern, line):
                yield name, number, match, line.strip()


def header_text(path):
    """Return the name and header of the main plugin file."""
    for file in sorted(plugin_root(path).glob("*.php")):
        text = read(file)[:8192]
        if "Plugin Name:" in text:
            return file.name, text
    raise ValueError("No file with a 'Plugin Name:' header found")


def header_field(text, field):
    match = re.search(rf"^[ \t/*#@]*{field}:(.*)$", text, re.M | re.I)
    return match.group(1).strip() if match else None

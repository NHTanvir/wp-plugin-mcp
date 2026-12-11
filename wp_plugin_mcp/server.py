"""Stdio transport: one JSON message per line."""

import importlib
import json
import pkgutil
import sys

from .protocol import error, handle


def load_tools():
    """Import the package's modules so that they register their tools."""
    package = __name__.rpartition(".")[0]
    for module in pkgutil.iter_modules(sys.modules[package].__path__):
        importlib.import_module(f"{package}.{module.name}")


def serve(stdin, stdout):
    for line in stdin:
        if not line.strip():
            continue
        try:
            message = json.loads(line)
        except ValueError:
            reply = error(None, -32700, "Parse error")
        else:
            reply = handle(message)
        if reply is not None:
            stdout.write(json.dumps(reply) + "\n")
            stdout.flush()


def main():
    load_tools()
    serve(sys.stdin, sys.stdout)

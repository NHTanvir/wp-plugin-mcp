"""Tool registry and MCP requests over JSON-RPC 2.0."""

import inspect
import json

from . import __version__

VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
TYPES = {"string": str, "integer": int}
TOOLS = {}


def tool(description, **arguments):
    """Register a function as a tool; arguments maps names to descriptions."""

    def decorator(func):
        parameters = inspect.signature(func).parameters
        properties = {
            name: {"type": "integer" if param.annotation is int else "string",
                   "description": arguments[name]}
            for name, param in parameters.items()
        }
        required = [name for name, param in parameters.items()
                    if param.default is param.empty]
        TOOLS[func.__name__] = {
            "func": func,
            "info": {
                "name": func.__name__,
                "description": description,
                "inputSchema": {"type": "object", "properties": properties,
                                "required": required},
                "annotations": {"readOnlyHint": True},
            },
        }
        return func

    return decorator


def check_arguments(schema, arguments):
    for name in schema["required"]:
        if name not in arguments:
            raise ValueError(f"Missing argument: {name}")
    for name, value in arguments.items():
        if name not in schema["properties"]:
            raise ValueError(f"Unknown argument: {name}")
        kind = schema["properties"][name]["type"]
        if isinstance(value, bool) or not isinstance(value, TYPES[kind]):
            raise ValueError(f"Argument {name} must be of type {kind}")


def call_tool(params):
    entry = TOOLS[params["name"]]
    arguments = params.get("arguments") or {}
    try:
        check_arguments(entry["info"]["inputSchema"], arguments)
        text, failed = json.dumps(entry["func"](**arguments), indent=2), False
    except Exception as exc:  # a failing tool must not stop the server
        text, failed = f"{type(exc).__name__}: {exc}", True
    return {"content": [{"type": "text", "text": text}], "isError": failed}


def error(request_id, code, message):
    return {"jsonrpc": "2.0", "id": request_id,
            "error": {"code": code, "message": message}}


def handle(message):
    """Return the reply to a message, or None for notifications."""
    if not isinstance(message, dict):
        return error(None, -32600, "Invalid request")
    if "id" not in message:
        return None
    request_id, method = message["id"], message.get("method")
    params = message.get("params")
    params = params if isinstance(params, dict) else {}
    if method == "initialize":
        asked = params.get("protocolVersion")
        result = {
            "protocolVersion": asked if asked in VERSIONS else VERSIONS[0],
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "wp-plugin-mcp", "version": __version__},
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [entry["info"] for entry in TOOLS.values()]}
    elif method == "tools/call":
        if params.get("name") not in TOOLS:
            return error(request_id, -32602, f"Unknown tool: {params.get('name')}")
        result = call_tool(params)
    else:
        return error(request_id, -32601, f"Method not found: {method}")
    return {"jsonrpc": "2.0", "id": request_id, "result": result}

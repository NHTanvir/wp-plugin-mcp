"""Tools that point at code with possible security problems."""

import re

from .files import PATH, php_files, search
from .protocol import tool

SANITIZED = re.compile(
    r"\b(sanitize_\w+|absint|intval|esc_url_raw|wp_verify_nonce|isset|empty)\s*\(")
NONCE = re.compile(r"\b(check_ajax_referer|wp_verify_nonce|check_admin_referer)\s*\(")
GUARD = re.compile(r"defined\s*\(\s*['\"](ABSPATH|WPINC|WP_UNINSTALL_PLUGIN)['\"]")
ROUTE = re.compile(r"register_rest_route\s*\(.*?\)\s*;", re.S)


@tool("Find request data used without sanitizing on the same line.", path=PATH)
def find_unsanitized_input(path: str):
    hits = {(file, line): code for file, line, _, code
            in search(path, r"\$_(GET|POST|REQUEST|COOKIE)\s*\[")
            if not SANITIZED.search(code)}
    return [{"file": file, "line": line, "code": code}
            for (file, line), code in hits.items()]


@tool("Find $wpdb queries that contain variables but no prepare() call.", path=PATH)
def find_unprepared_sql(path: str):
    pattern = (r"\$wpdb->(query|get_results|get_row|get_var|get_col)"
               r"\s*\(\s*[\"'].*\$(?!wpdb->)\w+")
    return [{"file": file, "line": line, "code": code}
            for file, line, _, code in search(path, pattern) if "prepare(" not in code]


@tool("Find calls to eval, exec, unserialize and similar functions.", path=PATH)
def find_dangerous_functions(path: str):
    pattern = (r"(?<![\w>:$])(eval|exec|shell_exec|system|passthru|unserialize"
               r"|create_function)\s*\(")
    return [{"file": file, "line": line, "function": match[1], "code": code}
            for file, line, match, code in search(path, pattern)]


@tool("Find REST routes without a permission_callback.", path=PATH)
def find_open_rest_routes(path: str):
    return [{"file": file, "line": text.count("\n", 0, match.start()) + 1}
            for file, text in php_files(path) for match in ROUTE.finditer(text)
            if "permission_callback" not in match[0]]


@tool("Find files that add AJAX actions but never check a nonce.", path=PATH)
def find_ajax_without_nonce(path: str):
    return [{"file": file} for file, text in php_files(path)
            if re.search(r"add_action\s*\(\s*['\"]wp_ajax_", text)
            and not NONCE.search(text)]


@tool("Find PHP files that can be opened directly (no ABSPATH check).", path=PATH)
def check_direct_access(path: str):
    return [{"file": file} for file, text in php_files(path) if not GUARD.search(text)]

# wp-plugin-mcp: check WordPress plugins from your AI assistant

**wp-plugin-mcp is an MCP server that lets Claude, Cursor and other AI assistants inspect a WordPress plugin and report security risks, release mistakes and missing metadata.**

```bash
pip install git+https://github.com/NHTanvir/wp-plugin-mcp
claude mcp add wp-plugin -- wp-plugin-mcp
```

Then ask: *"Check the plugin in ./my-plugin for security problems."*

No dependencies, no API key, Python 3.10 or later. Works with Claude Code, Claude Desktop, Cursor and any other MCP client that runs stdio servers.

## Tools

| Tool | What it does |
|---|---|
| `plugin_headers` | Read the header of the main plugin file and list missing fields. |
| `check_readme` | Check readme.txt for the fields WordPress.org expects. |
| `check_versions` | Compare the plugin's Version header with the readme's Stable tag. |
| `list_hooks` | List the actions and filters the plugin attaches to. |
| `list_shortcodes` | List the shortcodes the plugin registers. |
| `check_text_domain` | Find translation calls whose text domain differs from the header. |
| `plugin_stats` | Count the plugin's PHP files, lines, functions and classes. |
| `find_unsanitized_input` | Find request data used without sanitizing on the same line. |
| `find_unprepared_sql` | Find $wpdb queries that contain variables but no prepare() call. |
| `find_dangerous_functions` | Find calls to eval, exec, unserialize and similar functions. |
| `find_open_rest_routes` | Find REST routes without a permission_callback. |
| `find_ajax_without_nonce` | Find files that add AJAX actions but never check a nonce. |
| `check_direct_access` | Find PHP files that can be opened directly (no ABSPATH check). |

## Other MCP clients

```json
{ "mcpServers": { "wp-plugin": { "command": "wp-plugin-mcp" } } }
```

## FAQ

### Does it change anything?

No. It only reads files in the folder you name, and never runs the plugin's code.

### What are its limits?

The checks match patterns, so review each finding. For example, input sanitized on a different line is still reported. The `vendor` and `node_modules` folders are skipped.

## Develop

```bash
python -m unittest discover -s tests
```

MIT licensed. Early release (0.1.0): bug reports are welcome.

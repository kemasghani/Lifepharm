#!/usr/bin/env python3
"""Switch app embeds on or off in a theme's config/settings_data.json, "current" block only.

    python3 tools/store-audit/app_embed.py <settings_data.json> off gorgias-live-chat-helpdesk/blocks/gorgias microsoft-clarity/blocks/clarity_js

Each name matches embeds whose type contains "shopify://apps/<name>/". Only the "disabled" line of a matching block
changes, so the rest of the file (comment header, key order, spacing) stays byte for byte. Exit 1 if a name matches nothing.
"""
import json
import re
import sys


def main() -> int:
    if len(sys.argv) < 4 or sys.argv[2] not in ("on", "off"):
        print(__doc__)
        return 2
    path, state, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    text = open(path, encoding="utf-8").read()
    data = json.loads(re.sub(r"^\s*/\*.*?\*/", "", text, flags=re.S))
    blocks = data["current"].get("blocks", {})
    status = 0
    for name in names:
        ids = [k for k, v in blocks.items() if f"shopify://apps/{name}/" in v.get("type", "")]
        if not ids:
            print(f"no embed matches {name}")
            status = 1
        for block_id in ids:
            pattern = re.compile(r'("%s": \{\s*"type": "[^"]+",\s*"disabled": )(true|false)' % block_id)
            text, n = pattern.subn(lambda m: m.group(1) + ("false" if state == "on" else "true"), text)
            if n != 1:
                print(f"{block_id}: expected one match, found {n}")
                return 1
            print(f"{block_id} {name}: {state}")
    open(path, "w", encoding="utf-8").write(text)
    return status


if __name__ == "__main__":
    sys.exit(main())

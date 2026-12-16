#!/usr/bin/env python3
"""Upload theme files from a local checkout to one theme with themeFilesUpsert (Admin API 2026-04).

For themes not connected to GitHub (staging, TD-032) and for a stalled GitHub sync (L-093).
Refuses a store's MAIN (live) theme, except on the staging store, whose MAIN theme is the redesign draft.
Text files go up as TEXT, everything else as BASE64. After the upload the theme's copy is read back and compared.

Usage:
  python3 tools/store-audit/theme_upload.py <store> <theme_id> <root> <file> [<file> ...] [--dry-run]
Example:
  python3 tools/store-audit/theme_upload.py staging 193151959352 . sections/lp-pdp-awards.liquid assets/lp-seal-monde.webp
"""
import base64
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shopify  # noqa: E402

TEXT_EXT = {".liquid", ".json", ".css", ".js", ".svg", ".txt", ".md"}

ROLE = "query Role($id: ID!) { theme(id: $id) { id name role } }"
UPSERT = """mutation Up($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $themeId, files: $files) { upsertedThemeFiles { filename } job { id } userErrors { field message } }
}"""
READ = """query Read($id: ID!, $names: [String!]!) { theme(id: $id) { files(filenames: $names, first: 50) { nodes { filename checksumMd5 body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""


def _json(text):
    """Parsed template or settings without app blocks and embeds: Shopify drops those of apps the store does not have installed."""
    data = json.loads(re.sub(r"^\s*/\*.*?\*/", "", text, flags=re.S))
    if not isinstance(data, dict):  # settings_schema.json is a list: nothing to strip
        return data
    # settings_data.json: app embeds of apps the store does not have are dropped the same way.
    current = data.get("current") if isinstance(data.get("current"), dict) else None
    if current and isinstance(current.get("blocks"), dict):
        current["blocks"] = {k: b for k, b in current["blocks"].items() if not str(b.get("type", "")).startswith("shopify://apps/")}
    for section in (data.get("sections") or {}).values():
        blocks = section.get("blocks") or {}
        apps = [k for k, b in blocks.items() if str(b.get("type", "")).startswith("shopify://apps/")]
        for k in apps:
            blocks.pop(k)
        if "block_order" in section:
            section["block_order"] = [k for k in section["block_order"] if k not in apps]
        if not blocks:
            section.pop("blocks", None)
            section.pop("block_order", None)
    return data


def same(f, node, root, md5):
    """Shopify re-serialises JSON templates on save, so JSON is compared parsed; everything else by checksum."""
    if not node:
        return False
    if f.endswith(".json"):
        content = (node.get("body") or {}).get("content")
        return content is not None and _json(content) == _json(open(os.path.join(root, f), encoding="utf-8").read())
    return node["checksumMd5"] == md5


def main(argv):
    dry = "--dry-run" in argv
    args = [a for a in argv if a != "--dry-run"]
    if len(args) < 4:
        sys.exit(__doc__)
    store, theme_id, root, files = args[0], args[1], args[2], args[3:]
    gid = f"gid://shopify/OnlineStoreTheme/{theme_id}"
    theme = shopify.gql(store, ROLE, {"id": gid})
    theme = theme.get("data", theme)["theme"]
    if not theme:
        sys.exit(f"theme {theme_id} not found on {store}")
    if theme["role"] == "MAIN" and store != "staging":
        sys.exit(f"refused: {theme['name']} is the live theme on {store}")
    print(f"{store} · {theme['name']} ({theme['role']})")

    payload, local_md5 = [], {}
    for f in files:
        data = open(os.path.join(root, f), "rb").read()
        local_md5[f] = hashlib.md5(data).hexdigest()
        if os.path.splitext(f)[1] in TEXT_EXT:
            body = {"type": "TEXT", "value": data.decode("utf-8")}
        else:
            body = {"type": "BASE64", "value": base64.b64encode(data).decode()}
        payload.append({"filename": f, "body": body})
        print(f"  {'would upload' if dry else 'upload'} {f} ({len(data)} bytes, {body['type']})")
    if dry:
        return

    for i in range(0, len(payload), 20):
        r = shopify.gql(store, UPSERT, {"themeId": gid, "files": payload[i:i + 20]})
        r = r.get("data", r)["themeFilesUpsert"]
        if r["userErrors"]:
            sys.exit(f"userErrors: {r['userErrors']}")

    r = shopify.gql(store, READ, {"id": gid, "names": files})
    nodes = {n["filename"]: n for n in r.get("data", r)["theme"]["files"]["nodes"]}
    bad = [f for f in files if not same(f, nodes.get(f), root, local_md5[f])]
    for f in files:
        print(f"  {'OK ' if f not in bad else 'DIFF'} {f}")
    if bad:
        sys.exit(f"{len(bad)} file(s) differ after upload")


if __name__ == "__main__":
    main(sys.argv[1:])

#!/usr/bin/env python3
"""Carry the store-specific parts of PDP B (D-220) from `us-pdp-b` into another store's B branch (D-240).

Shared code is merged with git; this script does the two files whose content differs per store:
  - locales/en.default.json: adds the `lp.pdpb` strings (UI labels only, no prices or claims);
  - templates/product.laminine.json: the LAMININE-only B settings (Skio plan picker options, summary without the
    short tagline, the "New to LAMININE?" size note under the size cards). Block ids are found by type, because they
    differ per store.

Usage (from the store's B worktree):
  python3 tools/store-audit/pdp_b_port.py [--source us-pdp-b] [--check]
"""
import json
import re
import subprocess
import sys

SOURCE = sys.argv[sys.argv.index("--source") + 1] if "--source" in sys.argv else "us-pdp-b"
CHECK = "--check" in sys.argv
SKIO_KEYS = ("discount_format", "discount_text", "additional_subscription_content", "lp_frequency_link",
             "lp_frequency_text", "lp_frequency_change", "onetime_first", "start_onetime")


def split(text):
    head = re.match(r"^\s*/\*.*?\*/\s*", text, re.S)
    head = head.group(0) if head else ""
    return head, json.loads(text[len(head):])


def source(path):
    return split(subprocess.run(["git", "show", f"{SOURCE}:{path}"], capture_output=True, text=True, check=True).stdout)[1]


def blocks_of(template, type_test):
    blocks = template["sections"]["main"]["blocks"]
    return [k for k, b in blocks.items() if type_test(b.get("type", ""))]


def port_locale(data):
    data.setdefault("lp", {})["pdpb"] = source("locales/en.default.json")["lp"]["pdpb"]


def port_laminine(data):
    src = source("templates/product.laminine.json")
    main, src_main = data["sections"]["main"], src["sections"]["main"]
    (src_skio,) = blocks_of(src, lambda t: "skio" in t)
    skio = blocks_of(data, lambda t: "skio" in t)
    if len(skio) != 1:
        raise SystemExit(f"expected one Skio block in the LAMININE template, found {skio}")
    for key in SKIO_KEYS:
        main["blocks"][skio[0]]["settings"][key] = src_main["blocks"][src_skio]["settings"][key]
    summary = main["blocks"].get("lp_summary", {}).get("settings", {})
    if "lp-pdp-summary" in summary.get("liquid", "") and "lead: false" not in summary["liquid"]:
        summary["liquid"] = summary["liquid"].replace("product: product", "product: product, lead: false")
    main["blocks"]["lp_size_note"] = src_main["blocks"]["lp_size_note"]
    order = main["block_order"]
    if "lp_size_note" not in order:
        order.insert(order.index("variant_picker") + 1, "lp_size_note")


def run(path, change):
    text = open(path, encoding="utf-8").read()
    head, data = split(text)
    change(data)
    out = head + json.dumps(data, indent=2, ensure_ascii=False) + ("\n" if text.endswith("\n") else "")
    print(f"{path}: {'unchanged' if out == text else ('would change' if CHECK else 'updated')}")
    if not CHECK:
        open(path, "w", encoding="utf-8").write(out)


run("locales/en.default.json", port_locale)
run("templates/product.laminine.json", port_laminine)

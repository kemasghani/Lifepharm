#!/usr/bin/env python3
"""Add the cart HSA/FSA locale keys (D-200) after lp.pay.hsa_fsa in locales/en.default.json.
Text edit, not a JSON rewrite, so each branch keeps its own formatting. Usage: add_hsa_keys.py <theme root>"""
import sys, json, re, pathlib
p = pathlib.Path(sys.argv[1]) / 'locales/en.default.json'
s = p.read_text()
if '"hsa_line"' in s:
    print('already there'); sys.exit(0)
m = re.search(r'(\n(\s*)"hsa_fsa": "Pay with HSA/FSA via Truemed")', s)
assert m, 'hsa_fsa key not found'
ind = m.group(2)
s = s[:m.end()] + f',\n{ind}"hsa_line": "Pay with HSA/FSA",\n{ind}"hsa_cart": "HSA/FSA eligible via Truemed"' + s[m.end():]
json.loads(re.sub(r'^\s*/\*.*?\*/', '', s, flags=re.S))
p.write_text(s)
print('added')

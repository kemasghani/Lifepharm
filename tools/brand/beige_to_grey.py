#!/usr/bin/env python3
"""Beige to style-guide grey (D-182, Letisha 2026-12-17: "change all the beige on the site to the light grey
we normally use on our style guide"). Grey = #E2E3E4, the light tint of Pantone 423.

Usage: python3 tools/brand/beige_to_grey.py <theme root> [--dry]
Maps every warm beige to the grey family, and darkens the muted text so it keeps WCAG AA on the grey.
Run it on each branch's checkout: store-specific files (settings_data, templates) are edited in place, never copied.
"""
import re, sys, glob, os

HEX = {  # beige -> grey
    'f3efe7': 'e2e3e4',  # sand surface (footer, small surfaces) -> style-guide light grey
    'e9e7e3': 'e2e3e4',  # warm photo placeholder
    'fbf6ee': 'f1f1f2',  # faint warm tint (selected cards) -> half tint of the same grey
    'fdf4e7': 'f1f1f2',  # cream section ground
    'fff4e6': 'f1f1f2',  # cream panel
    'd9d4ca': 'cfd1d2',  # stone line / badge
    'e4dfd6': 'd9dadb',  # faint stone line
    '6b6a6c': '5f5e60',  # muted text: 4.9:1 on #E2E3E4 (was 4.2:1)
}
RGB = {
    '243 239 231': '226 227 228',
    '217 212 202': '207 209 210',
    '255 243 224': '241 241 242',
    '107 106 108': '95 94 96',
}
PATTERNS = ['assets/*.css', 'assets/*.js', 'sections/*.liquid', 'sections/*.json', 'snippets/*.liquid',
            'blocks/*.liquid', 'layout/*.liquid', 'templates/*.json', 'templates/**/*.json', 'config/settings_data.json']

def main(root, dry):
    total = 0
    files = sorted({f for pat in PATTERNS for f in glob.glob(os.path.join(root, pat), recursive=True)})
    for f in files:
            if f.endswith('.min.js') or '/vendor' in f:
                continue
            s = open(f, encoding='utf-8').read()
            n = s
            for a, b in HEX.items():
                n = re.sub(r'#' + a + r'\b', lambda m, b=b: '#' + (b.upper() if m.group(0)[1:].isupper() else b), n, flags=re.I)
            for a, b in RGB.items():
                n = re.sub(r'(?<![\d.])' + a + r'(?![\d.])', b, n)
            if n != s:
                c = sum(1 for x, y in zip(s.splitlines(), n.splitlines()) if x != y)
                total += c
                print(f'  {os.path.relpath(f, root)}: {c} line(s)')
                if not dry:
                    open(f, 'w', encoding='utf-8').write(n)
    print(f'{"would change" if dry else "changed"} {total} line(s)')

if __name__ == '__main__':
    main(sys.argv[1], '--dry' in sys.argv)

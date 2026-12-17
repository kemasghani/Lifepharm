#!/usr/bin/env python3
"""Turn on the FrontrowMD clinician reviews (two clinician evaluations) on the OMEGA+++ page (D-201).
The section custom_liquid_GPTmB3 already sits in templates/product.omega.json of every store, disabled.
It is switched on, loads after the first view like the badges (D-090), and moves above the Stamped reviews.
Usage: omega_clinician_reviews.py <theme root>"""
import json, re, sys, pathlib

KEY = "custom_liquid_GPTmB3"
STAMPED = "17128952497cac699c"
LIQUID = """{%- comment -%}FrontrowMD clinician reviews (D-201): two clinician evaluations of OMEGA+++, above the customer reviews. Loaded after the first view like the badges (D-090).{%- endcomment -%}
{%- if request.path contains '/products/omega' -%}
<section class="fr-testimonials">
  <template data-lp-after-view>
    <script async type="text/javascript" src="https://app.thefrontrowhealth.com/api/widgets/script?presentation_type=qual&product_id=6086"></script>
    <iframe id="frontrow-testimonials" class="iframe-frontrow-testimonials" title="FrontrowMD Clinician Reviews" frameborder="0" loading="lazy" src="https://app.thefrontrowhealth.com/api/widgets?presentation_type=qual&product_id=6086"></iframe>
  </template>
</section>
<style>
  .fr-testimonials { min-height: 1px; }
  iframe.iframe-frontrow-testimonials { display: block; width: 100%; border: 0; }
  iframe.iframe-modal-testimonials { z-index: 99999998; }
</style>
{%- endif -%}"""

p = pathlib.Path(sys.argv[1]) / "templates/product.omega.json"
raw = p.read_text()
m = re.match(r"\s*/\*.*?\*/\s*", raw, flags=re.S)
head = m.group(0) if m else ""
d = json.loads(raw[len(head):])
sec = d["sections"][KEY]
assert sec["type"] == "custom-liquid", sec["type"]
sec["settings"]["liquid"] = LIQUID
sec.pop("disabled", None)
order = d["order"]
order.remove(KEY)
order.insert(order.index(STAMPED), KEY)
assert len(order) <= 25
out = head + json.dumps(d, indent=2, ensure_ascii=False) + "\n"
p.write_text(out)
print("done:", KEY, "at", order.index(KEY), "of", len(order))

#!/usr/bin/env python3
"""Replace dead lifepharm.com/media links in product metafields and blog articles with the copies in Shopify Files (D-173, L-104).

Dry run by default. --write saves the old values first, changes the address only, reads every value back and
refuses to overwrite a metafield that changed in between (compareDigest).

Usage:
  python3 tools/store-audit/fix_dead_links.py <store> [--write --backup <dir outside the repo>]
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shopify  # noqa: E402

FILES = "https://cdn.shopify.com/s/files/1/0885/0128/9269/files/"
# old path after lifepharm.com/media/ -> file in Shopify Files
LINKS = {
    "pdf/laminine/ENG-LaminineBloodSugar-Study.pdf": "ENG-LaminineBloodSugar-Study.pdf",
    "Studies/Laminine%20CRP%20Andujar,_%20LAMININE.pdf": "LAMININE-CRP-Study.pdf",
    "Studies/18th%20European%20Diabetes%20Congress_%20Laminine.pdf": "LAMININE-18thEuropeanDiabetes-Congress.pdf",
    "Studies/PDR%202018%20final-2.pdf": "PDR-2018.pdf",
    "Studies/Hy,%20Laminine,%20blood%20sugar,%20abstract,%20preventive%20medicine%20journal_%20LAMININE.pdf": "LAMININE-HY-BloodSugar-PreventiveMedicineJournal.pdf",
    "pdf/laminine/ENG-LaminineCortisol-Study.pdf": "ENG-LaminineCortisol-Study.pdf",
    "pdf/ScienceArticles/LO-FertilityStudy-WhitePaper.pdf": "LO-FertilityStudy-WhitePaper.pdf",
    "studies/2019-01-30-Digestive-WhitePaper-PL-V1.pdf": "Digestive-Colon-WhitePaper.pdf",
    "pdf/ScienceArticles/I-ACN-Study.pdf": "I-ACN-Study.pdf",
    "pdf/ScienceArticles/LI-ClinicalStudy.pdf": "LI-ClinicalStudy.pdf",
    "Studies/2018-12-20-Lamiderm%20Study-WhitePaper-PL-V1.pdf": "Lamiderm-Study-WhitePaper.pdf",
    "Studies/Laminine%20and%20Lamiderm%20PDR%20article,%20word.pdf": "PDR-LAMININE-LamidermApex.pdf",
    "studies/Cellnergy-AchillesHeel-Study-ENG.pdf": "Cellnergy-AchillesHeel-Study-ENG.pdf",
    "studies/ENG-OMNIA-SkinCell-Study.pdf": "ENG-Omnia-SkinCell-Study.pdf",
    "studies/LAMININE-CellularHealth-Well-being.pdf": "2023-05-17-The_Role_of_LAMININE_in_Supporting_Cellular_Health_and_Well-being_3_dc63f558-4e9d-43b3-aedd-61ee2f3ec8e5.pdf",
    "studies/CellnergyPowerCream-WhitePaper-Sleep-ENG.pdf": "CellnergyPowerCream-WhitePaper-Sleep-ENG.pdf",
    "pdf/cellnergy/cellnergywellness-instructionmanual-eng.pdf": "cellnergywellness-instructionmanual-eng.pdf",
    "pdf/extrimshape/NA-ENG-ExtrimShape-QRS.pdf": "NA-ENG-ExtrimShape-QRS.pdf",
}
# The journal's site no longer answers; LifePharm supplied its own copy of the same 2017 conference paper.
OMICS = re.compile(r"https?://www\.omicsonline\.org/conference-proceedings/dermatology-2017-scientifictracks-abstracts\.digital/files/assets/basic-html/page-2\.html[^\"\\<> ]*", re.I)
OMICS_FILE = "LamidermApex-SkinProliferation-WhitePaper-2017.pdf"
UK_SKIP = ("studies/Cellnergy-AchillesHeel-Study-ENG.pdf",)  # off the UK since the MHRA review (D-159)
DEAD = re.compile(r"lifepharm\.com/media/[^\"\\<> ]*", re.I)
# The OMNIA study carried the title of a LAMININE study.
OMNIA_WRONG = "The Effects of Laminine on Normal Blood Sugar Levels"
OMNIA_RIGHT = "A Comprehensive Supplemental Formula for Healthy Skin, Hair and Nails"

PRODUCTS = "query Products($after: String) { products(first: 40, after: $after) { pageInfo { hasNextPage endCursor } nodes { id handle status metafields(first: 100) { nodes { id namespace key type value compareDigest } } } } }"
ARTICLES = "query Articles($after: String) { articles(first: 80, after: $after) { pageInfo { hasNextPage endCursor } nodes { id handle isPublished body updatedAt } } }"
SET = "mutation SetLinks($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { metafields { id value } userErrors { field message code } } }"
UPDATE = "mutation UpdateArticle($id: ID!, $a: ArticleUpdateInput!) { articleUpdate(id: $id, article: $a) { article { id body } userErrors { field message code } } }"


def fix(text, store):
    count = 0
    for old, new in LINKS.items():
        if store == "uk" and old in UK_SKIP:
            continue
        pattern = r"https?://(?:www\.)?lifepharm\.com/media/" + re.escape(old) + r"(?:\?ref=retaildirect(?:(?:&amp;|&)ref=retaildirect)*)?"
        text, n = re.subn(pattern, lambda _m: FILES + new, text, flags=re.I)
        count += n
    text, n = OMICS.subn(FILES + OMICS_FILE, text)
    return text, count + n


def main():
    args = sys.argv[1:]
    store, write = args[0], "--write" in args
    backup = args[args.index("--backup") + 1] if "--backup" in args else None
    if write and not backup:
        sys.exit("--write needs --backup <dir>")
    products, e1 = shopify.paged(store, PRODUCTS, ["products"])
    articles, e2 = shopify.paged(store, ARTICLES, ["articles"])
    if e1 or e2:
        sys.exit(f"read failed: {e1 or e2}")
    jobs, left = [], []
    for p in products:
        for m in p["metafields"]["nodes"]:
            new, n = fix(m["value"], store)
            note = ""
            if p["handle"].startswith("omnia") and m["namespace"] + "." + m["key"] == "custom.studies" and OMNIA_WRONG in new:
                new, note = new.replace(OMNIA_WRONG, OMNIA_RIGHT), " + study title"
            left += [f"{p['handle']} ({p['status']}): {u}" for u in DEAD.findall(new)]
            if new != m["value"]:
                json.loads(new) if m["type"] == "rich_text_field" else None
                jobs.append({"kind": "metafield", "owner": p["id"], "handle": p["handle"], "status": p["status"], "n": n, "note": note,
                             "field": m["namespace"] + "." + m["key"], "type": m["type"], "digest": m["compareDigest"], "old": m["value"], "new": new})
    for a in articles:
        new, n = fix(a["body"] or "", store)
        left += [f"{a['handle']}: {u}" for u in DEAD.findall(new)]
        if n:
            jobs.append({"kind": "article", "owner": a["id"], "handle": a["handle"], "status": "", "n": n, "note": "", "field": "body", "old": a["body"], "new": new})
    for j in jobs:
        print(f"  {j['kind']:9} {j['handle'][:70]} {j['status']} {j['field']}: {j['n']} links{j['note']}")
    print(f"{store}: {len(jobs)} values, {sum(j['n'] for j in jobs)} links; still dead: {len(left)}")
    for line in sorted(set(left)):
        print("  dead", line)
    if not write or not jobs:
        return 0
    os.makedirs(backup, exist_ok=True)
    path = os.path.join(backup, f"{store}.json")
    if os.path.exists(path):
        sys.exit(f"{path} exists, will not overwrite a backup")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(jobs, fh, ensure_ascii=False, indent=1)
    bad = 0
    for j in jobs:
        if j["kind"] == "metafield":
            ns, key = j["field"].split(".", 1)
            r = shopify.gql(store, SET, {"m": [{"ownerId": j["owner"], "namespace": ns, "key": key, "type": j["type"], "value": j["new"], "compareDigest": j["digest"]}]})
            d = (r.get("data") or {}).get("metafieldsSet") or {}
            got = (d.get("metafields") or [{}])[0].get("value")
            ok = not d.get("userErrors") and got is not None and (got == j["new"] or (j["type"] == "rich_text_field" and json.loads(got) == json.loads(j["new"])))
        else:
            r = shopify.gql(store, UPDATE, {"id": j["owner"], "a": {"body": j["new"]}})
            d = (r.get("data") or {}).get("articleUpdate") or {}
            ok = not d.get("userErrors") and (d.get("article") or {}).get("body") == j["new"]
        if not ok:
            bad += 1
            print("  PROBLEM", j["handle"], r.get("errors") or d.get("userErrors") or "stored value differs from what was sent")
    print(f"{store}: wrote {len(jobs) - bad} of {len(jobs)}, backup {path}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

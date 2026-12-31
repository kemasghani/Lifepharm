"""Write the PDP comparison tables (Letisha's "LifePharm Product Comparisons" sheet, 2026-12-14) into a theme's
product templates as lp-pdp-compare blocks. Merges into each template: other sections and section settings stay.
Usage: python3 tools/store-audit/pdp_compare.py <theme root>   (run once per branch worktree)
Row: (feature, them) where them is '' for a cross, True when typical brands also have it, or a short text."""
import json, re, sys

X, YES = '', True
STUDY = 'Study results are averages within normal ranges. Individual results may vary.'
FDA = ('<strong>These statements have not been evaluated by the Food and Drug Administration. '
       'These products are not intended to diagnose, treat, cure, or prevent any disease.</strong>')
GUARANTEE = ('60-day money-back guarantee', X)

DATA = {
    'laminine': dict(label='LAMININE', context='Compared with typical amino acid and protein supplements.', rows=[
        ('Exclusive egg extract (only from LifePharm)', X),
        ('Naturally occurring growth factors (FGF-2)', X),
        ('Protein blend: egg extract + marine cartilage + pea protein', 'Usually isolated amino acids'),
        ('Studied in humans as the finished formula', 'Rarely'),
        ('Supports healthy cortisol levels*', 'Rarely'),
        ('Studied for telomerase activity, the enzyme that maintains telomeres*', X),
        ('Studied for maintaining healthy blood sugar levels*', X),
        ('Full spectrum amino acid profile', 'Varies'),
        GUARANTEE], notes=[
        '* Cortisol: 28 adults; average cortisol normalised 23.7% within the normal range.',
        '* Telomerase: 8 adults over 90 days; half showed increased telomerase activity. The study measured enzyme activity, not telomere length.',
        '* Blood sugar: 12-week pilot study of 11 adults; a significant HbA1c improvement was seen in adults with higher-than-normal levels who were not on medication.']),
    'omega': dict(label='OMEGA+++', context='Compared with typical fish oil and krill oil supplements.', rows=[
        ('Omega 3, 6 and 9 in one softgel', 'Usually omega-3 only'),
        ('Contains omegas from a rare South American fish and Mediterranean plants', 'Standard fish or krill oil'),
        ('Contains CoQ10, extended release over 24 hours', X),
        ('Contains Vitamin K2 (MK-7) from natto', 'Rarely'),
        ('Exclusive egg extract with growth factors', X),
        ('Studied in humans as the finished formula', 'Rarely'),
        ('Supports healthy cholesterol levels*', 'Rarely'),
        ('Friend of the Sea certified', 'Varies'),
        GUARANTEE], notes=[
        '* 12-week double-blind, placebo-controlled study of 15 adults: at 8 weeks, total cholesterol down 9.8% and LDL down 19.6%, within healthy ranges.']),
    'digestive': dict(label='DIGESTIVE+++', context='Compared with typical probiotic and digestive enzyme supplements.', rows=[
        ('Probiotic survives the digestive tract', 'Varies'),
        ('Prebiotic blend to feed the probiotic', 'Sold separately'),
        ('11 digestive enzymes', 'Sold separately'),
        ('Flaxseed for plant omega (ALA) and fibre', X),
        ('Probiotic, prebiotics and enzymes in one capsule', 'Rarely'),
        ('Studied in humans as the finished formula*', 'Rarely'),
        ('Early study: 39% average rise in butyrate*', X),
        GUARANTEE], notes=[
        '* Early pilot study: 4 adults over 4 weeks, taking DIGESTIVE+++ with LAMININE. Butyrate is the main fuel for cells lining the colon that help improve nutrient absorption. A promising trend; the authors note further studies are warranted.']),
    'immune': dict(label='IMMUNE+++', context='Compared with typical vitamin C and mushroom immune supplements.', rows=[
        ('Life-C Blend: vitamin C made for 24-hour support', 'Standard vitamin C'),
        ('Reishi, maitake and turkey tail mushrooms together', 'Usually one mushroom'),
        ('Botanicals: camu camu, acerola, ashwagandha, sea buckthorn, pomegranate', 'Rarely'),
        ('Studied in humans as the finished formula', 'Rarely'),
        ('Studied for white blood cell count*', X),
        ('Vegan', 'Varies'),
        GUARANTEE], notes=[
        '* 12-week placebo-controlled study, ages 18 to 85. IMMUNE+++ alone (double-blind): total white blood cells up 12.6%. Taken with LAMININE (not blinded): up 53.8%. Increases stayed within the normal range.']),
    'omnia': dict(label='OMNIA', context='Compared with typical hair, skin and nail supplements.', rows=[
        ('Exclusive egg extract with growth factors (FGF-2)', X),
        ('Contains marine collagen + hyaluronic acid', 'Often collagen alone'),
        ('Contains spirulina, a superfood plant protein rich in antioxidants', 'Rarely'),
        ('Contains an antioxidant blend: grape seed, selenium, zinc, magnesium', 'Sometimes'),
        ('Contains a full B-vitamin complex', 'Often biotin only'),
        ('Contains red clover blossoms', 'Rarely'),
        ('Skin, hair and nails in one capsule', YES),
        ('NSF certified, non-GMO, gluten-free, made in the USA', 'Varies'),
        GUARANTEE], notes=[]),
    'extrim-shape': dict(label='EXTRIM SHAPE', context='Compared with typical weight management supplements.', rows=[
        ('Exclusive egg extract with growth factors', X),
        ('Helps balance the impact of carbs and curb sweet cravings', 'Sometimes'),
        ('Contains three plant extracts for metabolism and appetite', 'Sometimes'),
        ('Contains plant extracts for fullness and regularity', 'Sometimes'),
        ('Three blends in one tablet', 'Rarely'),
        ('Bite the tablet to help curb a sugar craving', 'Rarely'),
        ('NSF certified, non-GMO, gluten-free, made in the USA', 'Varies'),
        GUARANTEE], notes=[]),
    'lamiderm-apex-smart-serum': dict(label='LAMIDERM APEX', context='Compared with typical anti-ageing face serums.', rows=[
        ('Exclusive egg extract with growth factors (FGF-2), for skin', X),
        ('Patented formula', 'Rarely'),
        ('Contains bakuchiol, a gentle plant-based retinol alternative', 'Sometimes'),
        ('Contains niacinamide', YES),
        ('Contains a shelf-stable vitamin C', 'Varies'),
        ('Clinically studied: wrinkle depth reduced 31.77% in 4 weeks*', 'Rarely'),
        ('Dermatest 5-Star Seal', 'Rarely'),
        ('Cruelty-free', 'Varies'),
        GUARANTEE], notes=[
        '* Dermatest study: 20 women aged 40 to 66, applied twice daily for 4 weeks. Wrinkle depth down 31.77%, firmness up 14.63%, dark spots down 68.61% (all p&lt;0.001).']),
    'cellnergy-footcharge': dict(label='CELLNERGY FOOTCHARGE', context='Compared with typical foot massagers and foot stimulators.', rows=[
        ('CellWave low-frequency nerve stimulation', 'Sometimes'),
        ('Terahertz resonance (~1 THz)', X),
        ('Infrared heat, 38 to 45°C', 'Sometimes'),
        ('Three technologies in one device', 'Rarely'),
        ('Several modes, including Relax, Strength and Kneading', 'Varies'),
        ('Designed to support circulation, balance and restful sleep', 'Sometimes'),
        ('Patent-pending design', 'Rarely'),
        ('CE, UL, ISO 9001 and ISO 14001', 'Varies'),
        GUARANTEE], notes=[]),
    'cellnergy-wellness': dict(label='CELLNERGY WELLNESS', context='Compared with typical red light therapy devices.', rows=[
        ('630 nm red light', 'Common'),
        ('Terahertz waves', X),
        ('Controlled heat therapy', 'Sometimes'),
        ('Red light, terahertz and heat in one device', 'Rarely'),
        ('Designed to support skin collagen, circulation and muscle recovery', 'Sometimes'),
        ('10 minutes per area, used from 8 to 12 inches away', 'Varies'),
        ('Patent-pending design', 'Rarely'),
        ('CE, UL, ISO 9001 and ISO 14001', 'Varies'),
        GUARANTEE], notes=[]),
    'cellnergy-hydration-system': dict(label='CELLNERGY HYDRATION SYSTEM', context='Compared with typical alkaline and hydrogen water bottles.', rows=[
        ('Alkaline water (bottled water at pH 6 conditions to about pH 9)*', 'Sometimes'),
        ('Molecular hydrogen', 'Sometimes'),
        ('Mineral diffuser: magnesium, calcium, potassium and chloride', 'Rarely'),
        ('Frequency built in: far-infrared media and a terahertz chip', X),
        ('Alkaline, hydrogen and minerals in one bottle', 'Rarely'),
        ('No powders or mixing: ready in about 15 minutes', 'Often drops or tablets'),
        ('Helps reduce chlorine in your tap water', 'Sometimes'),
        ('Mineral diffuser certified to NSF/ANSI 42', 'Rarely'),
        ('One bottle and six diffusers last a year', 'Varies'),
        GUARANTEE], notes=[
        '* pH result from a LifePharm demonstration, not a study.',
        'NSF/ANSI 42 certification applies to the mineral diffuser media, which is independently tested so nothing harmful leaches into your water. It does not cover the bottle itself.']),
}

# template -> (products, pick the product on each block, insert after one of these sections if missing)
TEMPLATES = {
    'product.json': (['digestive', 'immune', 'omnia', 'extrim-shape', 'omega'], True, ['lp_pdp_formula']),
    'product.laminine.json': (['laminine'], False, ['lp_pdp_formula']),
    'product.omega.json': (['omega'], False, ['lp_pdp_formula']),
    'product.lamiderm-apex.json': (['lamiderm-apex-smart-serum'], False, ['lp_pdp_formula']),
    'product.cellnergy-footcharge.json': (['cellnergy-footcharge'], False, ['lp_modes', 'lp_tech']),
    'product.one-time-purchase.json': (['cellnergy-wellness'], True, ['lp_benefits', 'lp_tech']),
    'product.cellnergy-water-bottle.json': (['cellnergy-hydration-system'], False, ['lp_tech']),
}

SETTINGS = {
    'eyebrow': 'A higher standard', 'prefix': 'How', 'suffix': 'compares',
    'text': '<p>Held to standards many brands never publish, and backed by our 60-day money-back guarantee.</p>',
    'feature_label': 'Feature', 'other_label': 'Typical brands', 'other_value': 'No', 'guarantee_row': '60-Day Money-Back Guarantee',
}


def notes_html(notes):
    return ''.join(f'<p>{n}</p>' for n in notes + [STUDY, FDA])


def blocks_for(handles, pick):
    blocks, order = {}, []
    for h in handles:
        d, key = DATA[h], re.sub(r'[^a-z0-9]', '', h)[:10]
        setup = {'label': d['label'], 'context': d['context'], 'notes': notes_html(d['notes'])}
        if pick: setup = {'product': h, **setup}
        blocks[f'{key}_setup'] = {'type': 'setup', 'settings': setup}; order.append(f'{key}_setup')
        for i, (feature, them) in enumerate(d['rows'], 1):
            row = {'feature': feature, 'other': them if isinstance(them, str) else '', 'other_yes': them is True}
            if pick: row = {'product': h, **row}
            blocks[f'{key}_r{i}'] = {'type': 'row', 'settings': row}; order.append(f'{key}_r{i}')
    return blocks, order


def apply(root):
    for name, (handles, pick, after) in TEMPLATES.items():
        path = f'{root}/templates/{name}'
        try: raw = open(path).read()
        except FileNotFoundError: print(f'  skip {name} (not in this branch)'); continue
        m = re.match(r'^\s*(/\*.*?\*/)\s*', raw, flags=re.S)
        data = json.loads(raw[m.end():] if m else raw)
        key = next((k for k, s in data['sections'].items() if s['type'] == 'lp-pdp-compare'), None)
        if key is None:
            key = 'lp_pdp_compare'
            data['sections'][key] = {'type': 'lp-pdp-compare', 'settings': {**SETTINGS, 'cert_fallback': False}}
            anchor = next((a for a in after if a in data['order']), None)
            data['order'].insert(data['order'].index(anchor) + 1 if anchor else 1, key)
        sec = data['sections'][key]
        if sec.get('disabled'):
            # Switched off on purpose for this store, e.g. the UK CELLNERGY WELLNESS page after the MHRA review (D-159).
            print(f'  skip {name} (comparison switched off here)'); continue
        sec['blocks'], sec['block_order'] = blocks_for(handles, pick)
        assert len(data['order']) <= 25 and len(sec['block_order']) <= 50, name
        open(path, 'w').write((m.group(1) + '\n' if m else '') + json.dumps(data, indent=2, ensure_ascii=False) + '\n')
        print(f'  {name}: {len(sec["block_order"])} blocks for {", ".join(handles)}')


if __name__ == '__main__':
    apply(sys.argv[1].rstrip('/'))

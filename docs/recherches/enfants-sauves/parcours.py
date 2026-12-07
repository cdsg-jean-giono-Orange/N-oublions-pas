"""Parcours des enfants sauvés : type de refuge et étapes successives géolocalisées.

Entrée : docs/enfants-sauves.json, docs/justes-carte.json (et justes-france.json pour les CP).
Sortie : docs/enfants-parcours.json  {"types": {...}, "records": {id: {"type", "etapes": [...]}}}
Règles prudentes : une étape n'est retenue que si la commune est identifiée sans ambiguïté.
"""
import json, re, unicodedata, collections, pathlib, ast
ROOT = pathlib.Path(__file__).resolve().parents[3]
D = ROOT / 'docs'

def norm(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r"\bste?\b\.?", lambda m: 'sainte' if m.group(0).startswith('ste') else 'saint', s)
    return re.sub(r'[^a-z]+', ' ', s).strip()

TYPES = collections.OrderedDict([
    ('frontiere', ('Passage en Suisse ou en Espagne', r'suisse|espagne|fronti[eè]re|pyr[ée]n[ée]es? .*passe')),
    ('institution', ('Couvent, pensionnat, école ou hospice', r'couvent|pensionnat|s(?:œ|oe)urs?\b|abbaye|s[ée]minaire|religieu|orphelinat|internat|coll[eè]ge|lyc[ée]e|[ée]cole|hospice|pr[ée]ventorium|pouponni[eè]re|clinique|h[oô]pital|sanatorium|institution|cours ')),
    ('reseau', ('Maison d’enfants ou réseau de sauvetage', r'\bOSE\b|r[ée]seau|cimade|[ée]claireurs|maison d.enfants|colonie|UGIF|amiti[ée] chr[ée]tienne|ch[aâ]teau de la hille|\bEIF\b|\bMJS\b|comit[ée]')),
    ('campagne', ('Ferme, hameau ou village', r'ferme|village|campagne|hameau|lieu-dit|moulin|m[ée]tairie')),
    ('famille', ('Famille d’accueil', r'famille|chez (?:eux|elle|lui|sa|son|leur)|faux nom|fausse|nourrice|comme (?:leur|sa|son)|accueill|recueill|h[ée]berg|garder|[ée]lever|cach|loger|prendre')),
])

def classify(r):
    txt = ' '.join([r.get('name', ''), r.get('lieu', ''), r.get('faits', '')])
    for key, (_, rx) in TYPES.items():
        if re.search(rx, txt, re.I):
            return key
    return 'famille' if r.get('justes') else 'autre'

# --- géolocalisation des communes (index des Justes) ---
carte = json.load(open(ROOT / 'justes-carte.json'))
coords = collections.defaultdict(set)
for key, pt in carte.items():
    com = key.split('|')[0]
    coords[norm(com)].add(tuple(round(x, 3) for x in pt))
GRANDES = {'paris': (48.857, 2.352), 'lyon': (45.764, 4.836), 'marseille': (43.297, 5.381), 'nice': (43.703, 7.253),
           'toulouse': (43.604, 1.444), 'bordeaux': (44.838, -0.579), 'strasbourg': (48.573, 7.752), 'metz': (49.119, 6.175),
           'nancy': (48.692, 6.184), 'lille': (50.629, 3.057), 'grenoble': (45.188, 5.724), 'limoges': (45.834, 1.262),
           'vichy': (46.127, 3.426), 'annecy': (45.899, 6.129), 'drancy': (48.923, 2.445), 'rivesaltes': (42.769, 2.874),
           'gurs': (43.284, -0.739), 'marly le roi': (48.867, 2.093), 'pleaux': (45.135, 2.227), 'pithiviers': (48.172, 2.252), 'beaune la rolande': (48.071, 2.432)}

def point(com):
    n = norm(com)
    if n in GRANDES:
        return list(GRANDES[n])
    pts = coords.get(n, set())
    return list(next(iter(pts))) if len(pts) == 1 else None

STOP = {'france', 'zone', 'sud', 'nord', 'region', 'pres', 'commune', 'departement'}
def communes_du_lieu(lieu):
    """« A (Dep) et B (Dep) » ou « X, Commune (Dep) ; Y » → communes dans l'ordre."""
    out = []
    for part in re.split(r'\s+et\s+|\s*;\s*|\s+puis\s+', lieu):
        part = re.sub(r'\([^)]*\)', '', part).strip(' ,.')
        if not part:
            continue
        cand = part.split(',')[-1].strip()
        cand = re.sub(r"^(?:commune|pr[eè]s|près) d[e’']\s*|^commune de\s+|^pr[eè]s de\s+|^passage par\s+", '', cand, flags=re.I).strip()
        if cand and norm(cand) not in STOP:
            out.append(cand)
    return out

ORIGINE = re.compile(r"(?:juifs?|juives?|enfants?|fillettes?|gar[cç]ons?|famille|r[ée]fugi[ée]e?s?|venue?s?|arriv[ée]e?s?|expuls[ée]e?s?|chass[ée]e?s?)\s+(?:de|d[’'])\s*([A-ZÉ][\w’'\-]+(?:[- ](?:sur|en|le|la|les|de)[- ][A-ZÉ]?[\w’'\-]+)*)")
APRES = re.compile(r"(?:puis|ensuite|avant de)\b[^·]*?\b(?:à|en|vers|jusqu.à)\s+([A-ZÉ][\w’'\-]+(?:-[\w’'\-]+)*)")

MOUVEMENT = r"puis|passage|passer|transf[ée]r|venue?s? de|r[ée]fugi[ée]e?s? de|sortir|[ée]loign|conduire|emmener|accompagn|fuite|fuir|placer|envoyer|mettre (?:à l.abri|en s[ée]curit[ée])|soustraire|faire venir|ramener|gagner"

# Relus à la main : les deux lieux sont ceux des Justes ou de la famille, pas un trajet de l'enfant.
EXCLUS = {'10589A', '4599', '3518', '12747'}

def etapes(r):
    if r.get('dossier') in EXCLUS:
        return []
    noms = []
    faits = r.get('faits', '').split('·')[0]
    m = ORIGINE.search(faits)
    if m and point(m.group(1)):
        noms.append((m.group(1), 'origine'))
    for c in communes_du_lieu(r.get('lieu', '')):
        noms.append((c, 'refuge'))
    for m in APRES.finditer(faits):
        if point(m.group(1)):
            noms.append((m.group(1), 'suite'))
    if 'suisse' in faits.lower() and not any('suisse' in n.lower() for n, _ in noms):
        noms.append(('Suisse', 'frontiere'))
    res, vus = [], set()
    for nom, role in noms:
        p = [46.95, 7.45] if nom.lower() == 'suisse' else point(nom)
        if not p or tuple(p) in vus:
            continue
        vus.add(tuple(p))
        res.append({'lieu': nom, 'role': role, 'point': p})
    # On ne trace une flèche que si le dossier décrit un déplacement de l'enfant ou de sa famille,
    # et non deux lieux de vie des Justes.
    mouvement = re.search(MOUVEMENT, r.get('faits', ''), re.I) or any(e['role'] in ('origine', 'frontiere') for e in res)
    return res if len(res) >= 2 and mouvement else []

def main():
    recs = json.load(open(D / 'enfants-sauves.json'))['records']
    out, compte, avec_fleches = {}, collections.Counter(), 0
    for r in recs:
        enfants = r['enfants'] if isinstance(r['enfants'], list) else ast.literal_eval(r['enfants'])
        t = classify(r)
        e = etapes(r)
        out[r['id']] = {'type': t, 'etapes': e}
        compte[t] += len(enfants)
        avec_fleches += len(enfants) if e else 0
    types = {k: v[0] for k, v in TYPES.items()}
    types['autre'] = 'Parcours à préciser'
    json.dump({'types': types, 'records': out}, open(D / 'enfants-parcours.json', 'w'), ensure_ascii=False, indent=1)
    print(dict(compte), 'enfants avec flèches :', avec_fleches,
          'fiches :', sum(1 for v in out.values() if v['etapes']))

if __name__ == '__main__':
    main()

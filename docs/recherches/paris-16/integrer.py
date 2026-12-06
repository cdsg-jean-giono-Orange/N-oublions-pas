# Intègre le relevé du 16e dans le corpus commun : python3 docs/recherches/paris-16/integrer.py
# Règles (journal docs/chantier-enfants-paris.md) : un lieu par plaque ou stèle, une fiche par enfant « certain » ou
# « probable » relié à un lieu, lieux_associes pour les enfants déjà présents et pour ceux inscrits sur plusieurs plaques.
# Le script est idempotent : il retire d'abord les lieux paris-16-* puis les réécrit.
import json, os, re, unicodedata

os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPO = '../../..'
CORPUS = REPO + '/docs/enfants-corpus-pilote.json'
RELEVE = json.load(open(REPO + '/docs/enfants-releve-paris-16.json'))
corpus = json.load(open(CORPUS))
TRAINS = json.load(open(REPO + '/trains-deportation.json'))

AMEJD_ENFANTS = 'https://amejd16e.wordpress.com/enfants/'
AMEJD_ECOLES = 'https://amejd16e.wordpress.com/ecoles/'
MOIS = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()

norm = lambda s: unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().upper().strip()


def casse(mot):
    """ARNSTEIN -> Arnstein ; MARIE-FRANCE -> Marie-France."""
    return '-'.join(' '.join(p[:1].upper() + p[1:].lower() for p in part.split(' ')) for part in mot.split('-'))


def variantes_nom(brut):
    """'GRUMBERG OU GRUNBERG' -> ['Grumberg', 'Grunberg'] ; 'GARDONI (STOKVIS)' -> ['Gardoni', 'Stokvis']."""
    morceaux = re.split(r'\s+(?:ou|OU)\s+|\s*\(|\)', brut)
    return [casse(m.strip()) for m in morceaux if m and m.strip()]


def inscription(nom_inscrit):
    """'Marie France LAMBERT' -> ('Marie France', 'LAMBERT')."""
    mots = nom_inscrit.split()
    i = next(k for k, m in enumerate(mots) if m.isupper() and len(m) > 1 and k > 0)
    return ' '.join(mots[:i]), ' '.join(mots[i:])


def date_amejd(texte):
    return texte.split(',')[0].strip()


def date_klarsfeld(jjmmaa, annee_ref):
    j, m, a = map(int, jjmmaa.split('/'))
    a = 1900 + a if a < 100 else a
    return f"{'1er' if j == 1 else j} {MOIS[m - 1]} {a}"


convois_connus = set()
for t in TRAINS['trains']:
    m = re.match(r'^Convoi n° (\d+)(?: \((\d+)\))?$', t.get('numero', ''))
    if t.get('famille') == 'juifs' and m:
        convois_connus.update(filter(None, m.groups()))

STATUT = {
    'élève': 'Enfant déporté, inscrit comme élève sur la plaque de l’établissement.',
    'ancien élève': 'Enfant déporté, inscrit comme ancien élève sur la plaque de l’établissement.',
    'habitait le quartier': 'Enfant déporté, inscrit sur la plaque de l’établissement parmi les enfants du quartier.',
    'nommé sur la stèle des tout-petits': 'Enfant déporté, nommé sur la stèle des jeunes enfants non scolarisés.',
}

# 1. Lieux
records = [r for r in corpus['records'] if not r['id'].startswith('paris-16-')]
lieux = []
for l in RELEVE['lieux']:
    stele = l['categorie'] == 'plaque'
    faits = (f"Stèle inaugurée le {l['plaque_inauguree']}, consacrée aux jeunes enfants du 16ᵉ non scolarisés avant leur déportation. "
             if stele else
             f"Plaque apposée le {l['plaque_inauguree']}. Établissement mentionné sur la page des établissements scolaires de l’AMEJD du 16ᵉ. ")
    faits += 'Les fiches ci-dessous correspondent aux noms inscrits rapprochés d’une liste de convoi.'
    rec = {'id': l['id'], 'name': l['nom'], 'lieu': 'Paris 16e', 'departement': '75', 'address': l['adresse'],
           'paris': True, 'categories': [l['categorie']], 'faits': faits, 'sources': [AMEJD_ECOLES, AMEJD_ENFANTS],
           'enfants': []}
    if l['id'] == 'paris-16-stele-square-lamartine':
        rec['point'] = [48.8662, 2.2786]   # square Lamartine, repère approximatif (pas de numéro de rue)
        rec['approximate'] = True
    lieux.append(rec)
par_id = {r['id']: r for r in lieux}

# 2. Enfants déjà présents : index du corpus existant par (nom, prénom normalisés)
existants = {}
for r in records:
    for c in r.get('enfants', []):
        existants.setdefault((norm(c['nom']), norm(c['prenom'])), []).append(c)

ajoutes, associes, ecartes = [], [], []
for e in RELEVE['enfants']:
    if not e['lieux_16e']:
        continue
    conc = e['concordance']
    if not (conc.startswith('certaine') or conc.startswith('probable')):
        ecartes.append(f"{e['prenom_amejd'].title()} {e['nom_amejd'].title()} : {conc}")
        continue
    ids = [l['lieu'] for l in e['lieux_16e']]
    ids = list(dict.fromkeys(ids))
    prenom, nom_plaque = inscription(e['lieux_16e'][0]['nom_inscrit'])
    if ' ' in prenom and norm(prenom.replace(' ', '-')) == norm(e['prenom_amejd']):
        prenom = prenom.replace(' ', '-')            # « Marie France » -> « Marie-France » (graphie de l’AMEJD)
    noms = variantes_nom(e['nom_amejd'])
    nom = noms[0]

    deja = e.get('deja_dans_le_corpus')
    if deja:
        cibles = existants.get((norm(nom), norm(prenom))) or existants.get((norm(nom), norm(e['prenom_amejd'])))
        if not cibles:
            raise SystemExit(f"Fiche existante introuvable : {prenom} {nom}")
        for c in cibles:
            c['lieux_associes'] = list(dict.fromkeys((c.get('lieux_associes') or []) + ids))
        associes.append(f"{prenom} {nom}")
        continue

    k = e.get('klarsfeld') or {}
    alias = []
    for v in noms[1:] + [casse(nom_plaque)]:
        if norm(v) != norm(nom):
            alias.append(f"{prenom} {v}")
    for d in e['divergences']:
        m = re.match(r'graphie du nom : \S.* \(AMEJD\) / (.+) \(Klarsfeld\)', d)
        if m:
            alias.append(f"{prenom} {casse(m.group(1))}")
    for p in [k.get('prenom', ''), *re.split(r'\s+(?:OU|ou)\s+|[()?]', e['prenom_amejd'])]:
        p = casse(p.strip())
        compact = lambda s: re.sub(r'[\s-]', '', norm(s))
        if len(p) > 2 and compact(p) != compact(prenom) and not compact(prenom).startswith(compact(p)):
            alias.append(f"{p} {nom}")
    alias = list(dict.fromkeys(a for a in alias if norm(a) != norm(f'{prenom} {nom}')))

    enfant = {'nom': nom, 'prenom': prenom, 'naissance': date_amejd(e['naissance_amejd'])}
    convoi = re.match(r'\d+', e.get('convoi') or '')
    if convoi and convoi.group(0) in convois_connus:
        enfant['convoi'] = int(convoi.group(0))
    lien = e['lieux_16e'][0]['lien']
    enfant['statut'] = STATUT[lien]
    if conc.startswith('certaine'):
        rec_txt = 'Nom et date de naissance concordent entre le relevé de l’AMEJD du 16ᵉ et la liste du convoi publiée par Serge Klarsfeld.'
    else:
        rec_txt = ('Rapprochement probable, à vérifier : même nom et même prénom dans la liste du convoi publiée par Serge Klarsfeld, '
                   'mais la date de naissance diffère.')
    autres = [d for d in e['divergences']]
    if autres:
        rec_txt += ' Écarts relevés : ' + ' ; '.join(autres) + '.'
    if e.get('convoi') and not enfant.get('convoi'):
        rec_txt += f" Convoi indiqué : {e['convoi']}."
    enfant['recoupement'] = rec_txt
    if e.get('rentre'):
        enfant['retour'] = 'Retour de déportation signalé par la page des établissements de l’AMEJD du 16ᵉ.'
    if alias:
        enfant['alias'] = ' ; '.join(alias)
    if len(ids) > 1:
        enfant['lieux_associes'] = ids[1:]
    enfant['sources'] = [AMEJD_ENFANTS, AMEJD_ECOLES] + ([k['source']] if k.get('source') else [])
    par_id[ids[0]]['enfants'].append(enfant)
    ajoutes.append(f"{prenom} {nom}")

for r in lieux:
    r['enfants'].sort(key=lambda c: (norm(c['nom']), norm(c['prenom'])))
corpus['records'] = records + lieux
corpus['version'] = max(corpus.get('version', 0), 12)
with open(CORPUS, 'w', encoding='utf-8') as f:
    json.dump(corpus, f, ensure_ascii=False, indent=2)
    f.write('\n')

print(f"{len(lieux)} lieux, {len(ajoutes)} fiches ajoutées, {len(associes)} fiches existantes reliées : {', '.join(associes)}")
print('Écartés (relié à un lieu mais hors critères) :')
for x in ecartes:
    print('  -', x)

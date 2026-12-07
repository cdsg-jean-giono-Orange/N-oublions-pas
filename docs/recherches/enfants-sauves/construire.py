# Construit docs/enfants-sauves.json à partir des lots de recherche sur les Justes (docs/recherches/lot_*.json) :
#   python3 docs/recherches/enfants-sauves/construire.py
# Règle : un enfant est retenu si son prénom figure dans les « personnes aidées » du dossier (on écarte ainsi les
# enfants des Justes eux-mêmes) et si
#   a) le récit lui donne un âge (moins de 18 ans) ou une année de naissance (1924 ou après), ou
#   b) le récit ou la liste le désigne comme enfant (« sa fille Muguette », « leurs enfants Henri… », « la petite
#      Simone ») : il est alors marqué « âge non documenté ».
# Sont écartés : les homonymes du Mémorial des enfants déportés (Klarsfeld), les personnes décrites par un rôle
# d’adulte (assistante sociale, agent, docteur…), les « prénoms » qui ne sont pas des prénoms attestés.
# Les cas incertains (âges groupés, nom de famille introuvable, homonyme déporté) vont dans a-verifier.json, non publié.
import csv, glob, json, os, re, sys, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(ICI, '..', '..', '..')
SORTIE = os.path.join(REPO, 'docs', 'enfants-sauves.json')
CONTROLE = os.path.join(ICI, 'a-verifier.json')
KLARSFELD = sys.argv[1] if len(sys.argv) > 1 else None   # relevé TSV non versionné, pour écarter les homonymes déportés

norm = lambda s: re.sub(r'[^A-Z0-9]+', ' ', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().upper()).strip()
MAJ = r"[A-ZÀ-ÖØ-Þ][a-zà-öø-ÿ'’]+(?:-[A-ZÀ-ÖØ-Þ][a-zà-öø-ÿ'’]+)*"
MOTS_NON_PRENOMS = {'Le', 'La', 'Les', 'Leur', 'Leurs', 'Sa', 'Son', 'Ses', 'En', 'Au', 'Aux', 'Elle', 'Il', 'Ils', 'Elles', 'Mme', 'M',
                    'Madame', 'Monsieur', 'Mlle', 'Puis', 'Dès', 'Quand', 'Lorsque', 'Après', 'Avec', 'Chez', 'Pendant', 'Fin', 'Début', 'Une', 'Un'}
# « Prénom (Nom), née en 1936 » ou « Prénom, 10 ans » (dans la même proposition)
MOTIF = re.compile(r'(?P<prenom>' + MAJ + r')(?: (?P<nom>' + MAJ + r'))?,? (?:(?:qui a |âgée? de )?(?P<age>\d{1,2}) ans|n[ée]e? en (?P<an>19\d\d))\b')


# Mots qui désignent un enfant juste avant son prénom (« sa fille Muguette », « leurs enfants Henri, Suzanne… »,
# « la petite Simone ») : l’enfant est retenu même sans âge, marqué « âge non documenté ».
MOTS_ENFANT = re.compile(r"\b(?:fils|filles?|fillettes?|gar[çc]onnets?|gar[çc]ons?|enfants?|b[ée]b[ée]s?|nourrissons?|[ée]coli[èe]re?s?|"
                         r"[ée]l[èe]ves?|adolescente?s?|orphelin(?:e|es|s)?|petite?s?|cadet(?:te)?|benjamine?|jumeaux|jumelles?|"
                         r"pupilles?)\b", re.I)
MOTS_ADULTE = re.compile(r"\b(?:mari|épou(?:x|se)|veuve|veuf|parents|mère|père|grand-m[èe]re|grand-p[èe]re|belle-m[èe]re|beau-p[èe]re)\b", re.I)


ROLE_ADULTE = re.compile(r"\b(?:docteur|dr|assistante?s? sociale?s?|infirmi[èe]re|institut(?:eur|rice)|professeur|monit(?:eur|rice)|"
                         r"direct(?:eur|rice)|responsable|r[ée]sistante?|militante?|avocate?|m[ée]decin|ouvri[èe]re|rabbin|veuve|mari[ée]e?|agente?s?|chef|secr[ée]taire|employée?)\b", re.I)


def role_adulte(texte, prenom):
    return any(ROLE_ADULTE.search(texte[max(0, m.start() - 30):m.end() + 60]) for m in re.finditer(r'\b' + re.escape(prenom) + r'\b', texte))


NOMBRES = {'un': 1, 'deux': 2, 'trois': 3, 'quatre': 4, 'cinq': 5, 'six': 6, 'sept': 7, 'huit': 8, 'neuf': 9, 'dix': 10,
           'onze': 11, 'douze': 12, 'treize': 13, 'quatorze': 14, 'quinze': 15, 'seize': 16, 'dix-sept': 17}


def designe_enfant(texte, prenom):
    """Vrai si un mot d’enfance précède le prénom dans la même phrase, à moins de 70 caractères,
    sans mot d’adulte (« mère », « père »…) entre les deux."""
    for m in re.finditer(r'\b' + re.escape(prenom) + r'\b', texte):
        debut = max(texte.rfind('. ', 0, m.start()), texte.rfind('; ', 0, m.start()), m.start() - 70)
        avant = texte[max(debut, 0):m.start()]
        dernier = None
        for mot in MOTS_ENFANT.finditer(avant):
            if re.search(r'ancien(?:ne)?s?\s*$', avant[:mot.start()]):
                continue
            dernier = mot
        if dernier and not MOTS_ADULTE.search(avant[dernier.end():]):
            return True
    return False


# Communes et repères (centre de la commune) quand le lieu du dossier n'est pas une commune de justes-carte.json
COMMUNES_DOSSIER = {
    '7836': ('Nice', [43.7034, 7.2663]), '13008': ('Lévignac', [43.6667, 1.1956]),
    '9498': ('Brassy', [47.2050, 3.9400]), '13597': ('Ayrens', [44.9850, 2.3350]),
    '13672': ('Tronget', [46.4167, 3.0833]), '1807b': ('Capdenac-Gare', [44.5750, 2.0750]),
    '7301': ('Saint-Léon', [46.3870, 3.6550]), '9525': ('Quinssaines', [46.3270, 2.5180]),
    '11206': ('Saint-Florent-sur-Cher', [46.9940, 2.2510]), '11421': ('Abondant', [48.7880, 1.4410]),
    '9992': ('Blandainville', [48.3080, 1.2900]), '466': ('Saint-Gaultier', [46.6350, 1.4130]),
    '708': ('Vendœuvres', [46.8020, 1.3540]), '8672': ('Argenton-sur-Creuse', [46.5890, 1.5200]),
    '14100': ('Pierrefitte-ès-Bois', [47.5130, 2.7210]), '4005': ('Le Mazet-Saint-Voy', [45.0530, 4.2460]),
    '9565': ('Elne', [42.6000, 2.9710]), '11517': ('Paris 10e', [48.8760, 2.3610]),
    '11838': ('Paris 20e', [48.8630, 2.4010]), '12971b': ('Paris 12e', [48.8400, 2.3950]),
    '8374': ('Injoux-Génissiat', [46.0480, 5.8070]), '7111': ('Saint-Lô', [49.1160, -1.0900]),
    '12171': ('Chailles', [47.5420, 1.3150]), '11810b': ('Saint-Martin-Sainte-Catherine', [45.9640, 1.6100]),
    '10279': ('Sarlat-la-Canéda', [44.8900, 1.2160]), '10402': ('Périgueux', [45.1840, 0.7210]),
    '5380a': ('Aubazine', [45.1730, 1.6720]), '11093': ('Brantôme', [45.3620, 0.6500]),
    '9977': ('La Chapelle-Taillefert', [46.1050, 1.8250]),
    '11295a': ('Coulounieix-Chamiers', [45.1880, 0.6920]), '12250': ('Périgueux', [45.1840, 0.7210]),
    '14000': ('Thiviers', [45.4160, 0.9200]), '14662': ('Pomport', [44.7930, 0.4130]),
    '9489': ('Cazoulès', [44.8930, 1.4460]), '10589a': ('Saint-Raphaël', [45.3020, 1.0700]),
    '14098': ('Le Vaudreuil', [49.2540, 1.2090]), '12797': ('La Dorée', [48.4470, -0.9700]),
}

def personnes(aidees):
    """« Paula, Anna et Noah Ringart ; Rosa Oistrach » -> {prénom: (nom, nom de naissance)}.
    Les virgules séparent soit des prénoms d’une même famille (« Paula, Anna et Noah Ringart »),
    soit des personnes complètes (« Régine Fiszleiber (née Saltzman), Charles Rochman ») : un morceau réduit à un
    prénom est rattaché au morceau suivant."""
    res = {}
    groupes = []
    # « Enfants Tuchband (Marcel, Georges, Émile) » / « Famille Tzéhoval (Nison, Hasel) » -> prénoms rattachés au nom
    for m in re.finditer(r'(?:[Ee]nfants|[Ff]amille|[Ff]rères|[Ss]œurs)\s+(' + MAJ + r')\s*\(([^)]*)\)', aidees or ''):
        for p_ in re.findall(MAJ, m.group(2)):
            if p_ not in MOTS_NON_PRENOMS:
                res.setdefault(p_, (m.group(1), None))
    aidees = re.sub(r'(?:[Ee]nfants|[Ff]amille|[Ff]rères|[Ss]œurs)\s+' + MAJ + r'\s*\([^)]*\)', '', aidees or '')
    for bloc in re.split(r'\s*;\s*', aidees or ''):
        attente = ''
        for morceau in re.split(r',\s*(?![^()]*\))', bloc):
            texte = (attente + ', ' + morceau) if attente else morceau
            sans_paren = re.sub(r'\([^)]*\)', '', morceau)
            mots = [n for n in re.findall(MAJ, sans_paren) if n not in MOTS_NON_PRENOMS]
            if len(mots) <= 1 and '(' not in morceau:
                attente = texte
                continue
            groupes.append(texte)
            attente = ''
        if attente:
            groupes.append(attente)
    eclates = []
    for groupe in groupes:   # « Georges Miliband et Robert Frank » : deux personnes complètes
        parts = re.split(r'\s+et\s+', groupe)
        if len(parts) > 1 and all(len([n for n in re.findall(MAJ, re.sub(r'\([^)]*\)', '', q)) if n not in MOTS_NON_PRENOMS]) >= 2 for q in parts):
            eclates += parts
        else:
            eclates.append(groupe)
    for groupe in eclates:
        naissance = re.search(r'\(née? (' + MAJ + r')\)', groupe) or \
            (re.search(r'^\s*' + MAJ + r'(?:\s+' + MAJ + r')+\s*\((' + MAJ + r')\)\s*$', groupe) if not re.search(r'\bdite?\b|alias', groupe) else None)
        base = re.sub(r'\([^)]*\)', '', groupe)
        noms = [n for n in re.findall(MAJ, base) if n not in MOTS_NON_PRENOMS]
        if not noms:
            continue
        famille = noms[-1] if len(noms) > 1 else None
        for n in noms[:-1] if famille else noms:
            res.setdefault(n, (famille, naissance.group(1) if naissance else None))
    return res


# Cas relus à la main dans le récit du dossier (âges groupés ou nom de famille absent de la phrase).
MANUELS = {
    '11136': [('Benjamin', 'Asenhejm', None, 1933, None)],
    '9473': [('Rosette', 'Berengolc', 16, None, None), ('David', 'Berengolc', 15, None, None)],
    '4005': [('Cécile', 'Bulwa', None, 1928, 'Cécile Orfinger')],
    '7111': [('Suzy', 'Fruchter', 8, None, None), ('Janine', 'Fruchter', 5, None, None)],
    '5792': [('Renée', 'Wegner', 14, None, None), ('Charlotte', 'Wegner', 10, None, None)],
}


# Relevé fait sur les fiches de dossiers du Comité (âge ou année tirés du texte complet, enfant présent dans la liste officielle).
RELEVE = json.load(open(os.path.join(ICI, 'releve-dossiers.json'), encoding='utf-8')) if os.path.exists(os.path.join(ICI, 'releve-dossiers.json')) else {'enfants': []}
REPERES = {}
NAISSANCES_TEXTE = {}
DISTINCTS = set()   # (dossier, prénom) : identité vérifiée à la main comme distincte de l’homonyme déporté (champ « distinct_klarsfeld » du relevé, avec sa justification)
for _e in RELEVE['enfants']:
    if _e.get('distinct_klarsfeld'):
        DISTINCTS.add((_e['dossier'], _e['prenom']))
    MANUELS.setdefault(_e['dossier'], []).append((_e['prenom'], _e['nom'], _e.get('age'), _e.get('annee'), _e.get('alias') or ''))
    REPERES[(_e['dossier'], _e['prenom'])] = _e.get('repere')
    if _e.get('annee_texte'):
        NAISSANCES_TEXTE[(_e['dossier'], _e['prenom'])] = _e['annee_texte']


def phrase_de(recit, pos):
    debut = max(recit.rfind('. ', 0, pos), recit.rfind('; ', 0, pos)) + 2
    fin = min([i for i in (recit.find('. ', pos), recit.find('; ', pos)) if i != -1] or [len(recit)])
    return recit[max(debut, 0):fin]


def prenoms_connus():
    """Prénoms attestés (Mémorial Klarsfeld et corpus) : écarte les noms de famille pris pour des prénoms."""
    out = set()
    if KLARSFELD and os.path.exists(KLARSFELD):
        for r in csv.DictReader(open(KLARSFELD, encoding='utf-8'), delimiter='\t'):
            out.update(norm(r['prenom']).split())
    for fichier in ('enfants-corpus-pilote.json', 'enfants-avignon.json'):
        for r in json.load(open(os.path.join(REPO, 'docs', fichier), encoding='utf-8')).get('records', []):
            for c in r.get('enfants', []):
                out.update(norm(c.get('prenom')).split())
    return out


def noms_klarsfeld():
    if not KLARSFELD or not os.path.exists(KLARSFELD):
        return set()
    return {norm(r['nom']) for r in csv.DictReader(open(KLARSFELD, encoding='utf-8'), delimiter='\t')}


def deportes():
    if not KLARSFELD or not os.path.exists(KLARSFELD):
        return set()
    out = set()
    for r in csv.DictReader(open(KLARSFELD, encoding='utf-8'), delimiter='\t'):
        m = re.match(r'^\d{1,2}\.\d{1,2}\.(\d{2})', r['naissance'] or '')
        for t in norm(r['prenom']).split():
            out.add((norm(r['nom']), t, '19' + m.group(1) if m else ''))
    return out


def appliquer_enrichissements_manuels(records):
    chemin = os.path.join(ICI, 'enrichissements-manuels.json')
    with open(chemin, encoding='utf-8') as fichier:
        enrichissements = json.load(fichier)

    for ajout in enrichissements:
        dossier, prenom, nom = ajout['dossier'], ajout['prenom'], ajout['nom']
        correspondances = [
            (record, enfant)
            for record in records if record['dossier'].upper() == dossier.upper()
            for enfant in record['enfants']
            if norm(enfant['prenom']) == norm(prenom) and norm(enfant['nom']) == norm(nom)
        ]
        if len(correspondances) != 1:
            raise ValueError(f'Enrichissement manuel : {prenom} {nom}, dossier {dossier}, '
                             f'{len(correspondances)} fiche(s) trouvée(s).')
        record, enfant = correspondances[0]
        for cible, champs in ((record, ajout['lieu']), (enfant, ajout['fiche'])):
            for champ, valeur in champs.items():
                if champ == 'sources':
                    cible[champ] = list(dict.fromkeys([*cible.get(champ, []), *valeur]))
                elif champ == 'justes_lies':
                    autres = [lien for lien in cible.get(champ, [])
                              if lien['dossier'].upper() != dossier.upper()]
                    cible[champ] = [*valeur, *autres]
                else:
                    cible[champ] = valeur


def main():
    coords = json.load(open(os.path.join(REPO, 'justes-carte.json'), encoding='utf-8'))
    par_commune = {}
    for cle, pt in coords.items():
        par_commune.setdefault(norm(cle.split('|')[0]), pt)
    dep = deportes()
    # repli : commune de l’index des Justes (justes-france.json) pour le dossier -> point de justes-carte.json
    par_dossier = {}
    for pers in json.load(open(os.path.join(REPO, 'justes-france.json'), encoding='utf-8'))['personnes']:
        cle_c = f"{pers[5]}|{pers[7]}"
        if pers[4] and cle_c in coords:
            par_dossier.setdefault(str(pers[4]).upper(), (pers[5], coords[cle_c]))
    dep_sans_annee = {(a, b) for a, b, _c in dep}
    PRENOMS = prenoms_connus()
    NOMS_K = noms_klarsfeld()
    # enfants déjà présents dans le corpus principal hors déportation (refuges) : ne pas dupliquer
    deja = set()
    for fichier in ('enfants-corpus-pilote.json', 'enfants-avignon.json'):
        for r in json.load(open(os.path.join(REPO, 'docs', fichier), encoding='utf-8')).get('records', []):
            for c in r.get('enfants', []):
                if c.get('convoi') is None:
                    deja.add((norm(c.get('nom')), norm(c.get('prenom')).split(' ')[0] if c.get('prenom') else ''))

    dossiers = []
    for f in sorted(glob.glob(os.path.join(REPO, 'docs', 'recherches', 'lot_*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        xs = d if isinstance(d, list) else next((v for v in d.values() if isinstance(v, list) and v and isinstance(v[0], dict)
                                                  and 'recit' in v[0]), [])
        dossiers += xs
    # dossiers lus directement sur le site du Comité, absents des lots de travail
    connus = {str(x.get('numero')).upper() for x in dossiers}
    dossiers += [x for x in RELEVE.get('dossiers_supplementaires', []) if str(x['numero']).upper() not in connus]

    records, controle, vus = [], [], {}
    for x in dossiers:
        aidees = personnes(x.get('personnes_aidees'))
        recit = x.get('recit') or ''
        enfants = []
        candidats = []
        for m in MOTIF.finditer(recit):
            if m.group('prenom') in aidees:
                candidats.append((m.group('prenom'), int(m.group('age')) if m.group('age') else None,
                                  int(m.group('an')) if m.group('an') else None, m.group('nom'), m.start(), None))
        trouves = {c[0] for c in candidats}
        for prenom_e, (famille_e, _n) in aidees.items():
            if prenom_e in trouves or not famille_e or (PRENOMS and norm(prenom_e).split()[0] not in PRENOMS) \
                    or (PRENOMS and norm(famille_e) in PRENOMS and norm(famille_e) not in NOMS_K):
                continue
            if (designe_enfant(x.get('personnes_aidees') or '', prenom_e) or designe_enfant(recit, prenom_e)) \
                    and not role_adulte(recit, prenom_e):
                age_ex = re.search(r'\b' + re.escape(prenom_e) + r'\b[^.;]{0,40}?\b(\d{1,2}|' + '|'.join(sorted(NOMBRES, key=len, reverse=True)) + r') ans', recit)
                an_ex = re.search(r'\b' + re.escape(prenom_e) + r'\b[^.;]{0,40}?n[ée]e? (?:le [^.;]{0,20})?en (19\d\d)', recit)
                candidats.append((prenom_e, (int(age_ex.group(1)) if age_ex.group(1).isdigit() else NOMBRES[age_ex.group(1)]) if age_ex else None, int(an_ex.group(1)) if an_ex else None,
                                  None, max(recit.find(prenom_e), 0), None))
        manuels = MANUELS.get(str(x.get('numero')), [])
        if manuels:   # dossier relu à la main : seules les entrées vérifiées comptent
            candidats = []
        for prenom_m, nom_m, age_m, an_m, alias_m in manuels:
            aidees[prenom_m] = (nom_m, None)
            candidats.append((prenom_m, age_m, an_m, nom_m, 0, alias_m or ''))
        for prenom, age, an, nom_phrase, pos, alias_manuel in candidats:
            if (age is not None and age >= 18) or (an is not None and an < 1924):
                continue
            famille, naissance = aidees[prenom]
            nom = naissance or famille or nom_phrase
            cas = {'dossier': x.get('numero'), 'prenom': prenom, 'nom': nom, 'age': age, 'annee': an,
                   'phrase': phrase_de(recit, pos)[:300], 'source': x.get('source')}
            if not nom or (nom in aidees and alias_manuel is None):
                cas['motif'] = 'nom de famille introuvable'
                controle.append(cas)
                continue
            # âge seul : année de naissance estimée à partir de l’année du repère ou de la période (± 1 an)
            an_estime = None
            if age is not None and not an:
                ref = re.search(r'(19[34]\d)', (REPERES.get((str(x.get('numero')), prenom)) or '') + ' ' + (x.get('periode') or ''))
                an_estime = int(ref.group(1)) - age if ref else None
            proches = {str(an_estime + d_) for d_ in (-1, 0, 1)} if an_estime else set()
            if (str(x.get('numero')), prenom) in DISTINCTS:
                pass
            elif (an and any((norm(nom), t, str(an)) in dep for t in norm(prenom).split())) or \
               any((norm(nom), t, a_) in dep for t in norm(prenom).split() for a_ in proches) or \
               (not an and age is None and any((norm(nom), t) in dep_sans_annee for t in norm(prenom).split())):
                cas['motif'] = 'homonyme déporté (même nom, prénom et année) dans le Mémorial de Serge Klarsfeld'
                controle.append(cas)
                continue
            if (norm(nom), norm(prenom).split(' ')[0]) in deja:
                continue
            cle = (norm(prenom), norm(nom), an or age)
            meme_nom = [k for k in vus if k[:2] == cle[:2]]
            if meme_nom and (cle[2] is None or any(k[2] is None for k in meme_nom)):
                cle = meme_nom[0]
            rid = 'sauves-dossier-' + re.sub(r'[^0-9a-z]+', '-', str(x.get('numero')).lower())
            if cle in vus:   # même enfant dans un autre dossier (Justes différents) : une seule fiche, lieu associé
                premier = vus[cle]
                if rid not in premier.setdefault('lieux_associes', []) and rid != premier['_rid']:
                    premier['lieux_associes'].append(rid)
                    premier['sources'].append(x.get('source'))
                    premier['justes_lies'].append({'nom': x.get('justes'), 'dossier': str(x.get('numero'))})
                continue
            
            e = {'nom': nom, 'prenom': prenom}
            if naissance and famille and famille != naissance:
                e['alias'] = f'{prenom} {famille}'
            if alias_manuel:
                e['alias'] = alias_manuel
            if an:
                e['naissance'] = str(an)
            elif (str(x.get('numero')), prenom) in NAISSANCES_TEXTE:
                e['naissance'] = NAISSANCES_TEXTE[(str(x.get('numero')), prenom)]
            if age is not None:
                e['age_evenement'] = age
                e['age_repere'] = REPERES.get((str(x.get('numero')), prenom)) or 'au moment du sauvetage'
            if age is None and not an and (str(x.get('numero')), prenom) not in NAISSANCES_TEXTE:
                e['age_non_documente'] = True
            e['statut'] = 'Enfant caché et sauvé, protégé par ' + (x.get('justes') or 'des Justes parmi les Nations') + \
                          f" (Justes parmi les Nations, dossier {x.get('numero')})."
            e['sources'] = [x.get('source')]
            e['justes_lies'] = [{'nom': x.get('justes'), 'dossier': str(x.get('numero'))}]
            e['_rid'] = rid
            vus[cle] = e
            enfants.append(e)
        # âges groupés (« les sœurs Wegner, 14 et 10 ans ») : à vérifier à la main
        for m in ([] if str(x.get('numero')) in MANUELS else re.finditer(r'(' + MAJ + r'),? (\d{1,2}) et (\d{1,2}) ans', recit)):
            controle.append({'dossier': x.get('numero'), 'motif': 'âges groupés', 'phrase': phrase_de(recit, m.start())[:300],
                             'source': x.get('source')})
        rid = 'sauves-dossier-' + re.sub(r'[^0-9a-z]+', '-', str(x.get('numero')).lower())
        lie = any(rid in (e.get('lieux_associes') or []) for e in vus.values())
        if not enfants and not lie:
            continue
        lieu = x.get('lieu') or ''
        if re.search(r'\((?:Italie|Belgique|Hongrie|Croatie|Pays-Bas|Suisse|Allemagne|Pologne|Grèce|Lituanie|Ukraine|Serbie|Roumanie)\)\s*$', lieu):
            for e in enfants:
                vus.pop(next(k for k, v in vus.items() if v is e), None)
            continue   # sauvetage hors de France : hors du périmètre de la page
        commune = re.split(r'\s*[(,]|\s+et\s+', lieu)[0].strip()
        _fixe = COMMUNES_DOSSIER.get(str(x.get('numero')).lower())
        if _fixe and str(x.get('numero')).lower() in ('10589a', '14662', '9977'):
            commune = _fixe[0]
        rec = {'id': rid,
               'name': f"{commune or lieu} · enfants protégés par {x.get('justes')}",
               'lieu': lieu, 'departement': x.get('departement') or '', 'categories': ['refuge'],
               'date': None, 'faits': ' · '.join(filter(None, (x.get('geste'), x.get('periode')))),
               'justes': [x.get('justes')] if x.get('justes') else [],
               'sources': [x.get('source')], 'enfants': enfants}
        photos = [p for p in (x.get('photos') or []) if p.get('image')][:3]
        if photos:   # photos des Justes publiées par le Comité français pour Yad Vashem (dossier cité en source)
            rec['photos_justes'] = [{'image': p['image'], 'legende': p.get('legende') or '', 'source': 'Comité français pour Yad Vashem',
                                     'url': x.get('source')} for p in photos]
        rec['dossier'] = str(x.get('numero'))
        pt = par_commune.get(norm(commune))
        if not pt and rec['dossier'].upper() in par_dossier:
            commune, pt = par_dossier[rec['dossier'].upper()]
        fixe = COMMUNES_DOSSIER.get(rec['dossier'].lower())
        if fixe:
            commune, pt = fixe
        rec['commune'] = commune
        if pt:
            rec['point'], rec['approximate'] = pt, True
        rec.pop('date')
        records.append(rec)

    for r in records:
        for e in r['enfants']:
            e.pop('_rid', None)
    # Compléments tirés des listes de l'OSE (JewishGen / USHMM) : date et lieu de naissance, parcours
    _cp = os.path.join(ICI, 'complements-ose.json')
    if os.path.exists(_cp):
        _c = json.load(open(_cp, encoding='utf-8'))
        for k in _c['concordances']:
            for r in records:
                if r.get('dossier', '').upper() != k['dossier'].upper():
                    continue
                for e in r['enfants']:
                    if norm(e['prenom']) == norm(k['prenom']) and norm(e['nom']) == norm(k['nom']):
                        e['naissance'] = k['naissance']
                        e.pop('age_non_documente', None)
                        e['lieu_naissance'] = k['lieu_naissance']
                        e['parcours_ose'] = k['parcours_ose'] + (' (concordance probable)' if k.get('probable') else '')
                        if _c['url'] not in e['sources']:
                            e['sources'].append(_c['url'])
    appliquer_enrichissements_manuels(records)
    total = sum(len(r['enfants']) for r in records)
    doc = {'version': 1,
           'statut': 'Enfants juifs cachés et sauvés, relevés dans les récits des dossiers de Justes parmi les Nations (Comité français pour Yad Vashem). '
                     'Un enfant n’est retenu que si son âge ou son année de naissance est indiqué.',
           'records': records}
    json.dump(doc, open(SORTIE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(controle, open(CONTROLE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(dossiers)} dossiers lus ; {total} enfants sauvés retenus dans {len(records)} dossiers ; {len(controle)} cas à vérifier.')


if __name__ == '__main__':
    main()

# Construit docs/enfants-memorial.json à partir du relevé du Mémorial des enfants de Serge Klarsfeld :
#   python3 docs/recherches/memorial-enfants/construire.py chemin/vers/enfants-klarsfeld.tsv
# Le fichier TSV (convoi, nom, prénom, naissance, rassemblement, dernière adresse) n’est PAS versionné :
# il contient les adresses complètes. Seule la commune ou l’arrondissement de la dernière adresse est publié.
# Les enfants déjà présents dans le corpus (même nom, même date de naissance) ne sont pas dupliqués.
import csv, json, os, re, sys, unicodedata, collections

ICI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(ICI, '..', '..', '..')
SORTIE = os.path.join(REPO, 'docs', 'enfants-memorial.json')
SOURCE = 'https://phdn.org/archives/holocaust-history.org/klarsfeld/French%20Children/html%26graphics/'
MOIS = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()

norm = lambda s: re.sub(r'[^A-Z0-9]+', ' ', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().upper()).strip()


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip('-')


def casse(mot):
    return '-'.join(' '.join(p[:1].upper() + p[1:].lower() for p in part.split(' ')) for part in mot.strip().split('-'))


def naissance(texte):
    """'04.12.24 Paris 10' -> ('1924-12-04', 'Paris 10e')."""
    m = re.match(r'^(\d{1,2})\.(\d{1,2})\.(\d{2})\b\s*(.*)$', texte.strip())
    if not m:
        return None, texte.strip() or None
    j, mo, a, lieu = int(m.group(1)), int(m.group(2)), 1900 + int(m.group(3)), m.group(4).strip()
    iso = f'{a:04d}-{mo:02d}-{j:02d}' if 1 <= mo <= 12 and 1 <= j <= 31 else None
    return iso, paris(lieu) or None


def date_fr(iso):
    a, mo, j = map(int, iso.split('-'))
    return f"{'1er' if j == 1 else j} {MOIS[mo - 1]} {a}"


def paris(lieu):
    m = re.match(r'^Paris\s*0?(\d{1,2})$', lieu or '')
    if m:
        n = int(m.group(1))
        return f"Paris {n}{'er' if n == 1 else 'e'}"
    return lieu


UGIF_CENTRES = {'SECRETAN': 'Paris 19e', 'VAUQUELIN': 'Paris 5e', 'SAINT MARTIN DE VESUBIE': 'Saint-Martin-Vésubie'}   # centres d’enfants de l’UGIF (rafle du 22 au 25 juillet 1944)
# Lieux-dits ou noms de maison (domiciles) : ramenés à la commune, ou retirés si la commune n’est pas sûre.
LIEUX_PRIVES = {'CHALET IGO SAINT MARTIN VESUBIE': 'Saint-Martin-Vésubie', 'CHALET IGO ST MARTIN VESUBIE': 'Saint-Martin-Vésubie',
                'ST MARTIN VESUBIE': 'Saint-Martin-Vésubie', 'FBG DE LA POMME UZERCHE': 'Uzerche',
                'SAINT DENIS DE PILE VILLAGE DU NOUET': 'Saint-Denis-de-Pile', 'VALLON DES EAUX VIVES': None}
SANS_LIEU = re.compile(r'^(sans identit|n ?°|portant plaque|plaque|ag[ée]e de)', re.I)


def commune(adresse):
    """Dernière adresse -> commune ou arrondissement seulement (jamais la rue)."""
    morceaux = [m.strip(' -–') for m in re.split(r'\s+[–-]\s+|^[–-]\s*|\s+[–-]$', adresse or '')]
    morceaux = [m for m in morceaux if m and m.upper() != 'UGIF']
    for m in reversed(morceaux):
        if norm(m) in UGIF_CENTRES:
            return UGIF_CENTRES[norm(m)]
        if SANS_LIEU.match(m) or re.match(r'^\d{1,2}\.\d{1,2}\.\d{2}', m):
            return None
        if re.match(r'^Paris\s*\d', m):
            return paris(m)
        if re.search(r'\d+\s*,|\b(rue|avenue|av\.|bd|boulevard|place|impasse|passage|quai|cité|villa|chemin|route)\b', m, re.I):
            continue
        m = re.sub(r'\s*\([^)]*\)\s*$', '', m)          # « Tours (Indre-et-Loire) » -> « Tours »
        m = re.sub(r'\s+\d{1,2}$', '', m)                  # « Marseille 1 » -> « Marseille »
        m = re.sub(r'^St-', 'Saint-', m)
        if norm(m) in LIEUX_PRIVES:
            return LIEUX_PRIVES[norm(m)]
        return UGIF_CENTRES.get(norm(m), m) or None
    return None


ISO_DATE = re.compile(r'^(\d{1,2}|1er) (\w+) (\d{4})$')


def iso_existant(texte):
    texte = str(texte or '').strip()
    if re.match(r'^\d{4}-\d\d-\d\d$', texte):
        return texte
    m = ISO_DATE.match(texte)
    if m and m.group(2) in MOIS:
        j = 1 if m.group(1) == '1er' else int(m.group(1))
        return f'{int(m.group(3)):04d}-{MOIS.index(m.group(2)) + 1:02d}-{j:02d}'
    return None


# Repères approximatifs (centre de la commune ou de l’arrondissement) pour la carte.
# Repli : centre de commune pris dans justes-carte.json, seulement si le nom de commune y est unique
# (un nom porté par plusieurs communes, comme Saint-Denis, reste sans point plutôt que mal placé).
def _points_justes():
    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'justes-carte.json')
    try:
        coords = json.load(open(chemin, encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    par_nom = {}
    for cle, pt in coords.items():
        par_nom.setdefault(norm(cle.split('|')[0]), []).append(pt)
    res = {k: v[0] for k, v in par_nom.items() if len(v) == 1}
    # communes des Alpes-de-Haute-Provence et des Hautes-Alpes absentes de l’index des Justes ou nommées autrement
    res.update({'DIGNE': [44.0925, 6.2356], 'SISTERON': [44.1955, 5.9437], 'BARCELONNETTE': [44.3867, 6.6531]})
    return res


POINTS = {
    'Paris 1er': [48.8625, 2.3364], 'Paris 2e': [48.8683, 2.3428], 'Paris 3e': [48.8630, 2.3600], 'Paris 4e': [48.8543, 2.3576],
    'Paris 5e': [48.8445, 2.3507], 'Paris 6e': [48.8491, 2.3328], 'Paris 7e': [48.8562, 2.3121], 'Paris 8e': [48.8727, 2.3125],
    'Paris 9e': [48.8770, 2.3375], 'Paris 10e': [48.8762, 2.3608], 'Paris 11e': [48.8590, 2.3800], 'Paris 12e': [48.8400, 2.3880],
    'Paris 13e': [48.8283, 2.3623], 'Paris 14e': [48.8292, 2.3266], 'Paris 15e': [48.8401, 2.2930], 'Paris 16e': [48.8637, 2.2770],
    'Paris 17e': [48.8873, 2.3067], 'Paris 18e': [48.8925, 2.3480], 'Paris 19e': [48.8871, 2.3848], 'Paris 20e': [48.8634, 2.4012],
    'MARSEILLE': [43.2965, 5.3698], 'NICE': [43.7102, 7.2620], 'LYON': [45.7640, 4.8357], 'TOULOUSE': [43.6047, 1.4442],
    'BORDEAUX': [44.8378, -0.5792], 'NANCY': [48.6921, 6.1844], 'MONTREUIL': [48.8638, 2.4485], 'SAINT OUEN': [48.9123, 2.3343],
    'BAGNOLET': [48.8692, 2.4183], 'TOURS': [47.3941, 0.6848], 'SAINT MARTIN VESUBIE': [44.0689, 7.2564], 'AVIGNON': [43.9493, 4.8055],
}
POINTS_JUSTES = _points_justes()

PARTICULIERS = {
    '80': 'Déporté vers Bergen-Belsen (départs des 3 mai, 23 et 25 juillet 1944, regroupés par Serge Klarsfeld sous le numéro 80).',
    '81': 'Déporté par le convoi parti de Toulouse le 30 juillet 1944 (numéro 81 du Mémorial des enfants).',
    '82': 'Déporté par le convoi parti de Clermont-Ferrand le 22 août 1944 (numéro 82 du Mémorial des enfants).',
    '84': 'Déporté depuis le Nord ou le Pas-de-Calais par Malines, en Belgique (numéro 84 du Mémorial des enfants).',
    '85': 'Déporté ; son nom n’a pas été retrouvé sur les listes de déportation (numéro 85 du Mémorial des enfants).',
    '86': 'Mort dans un camp d’internement français ou tué en France (numéro 86 du Mémorial des enfants) : pas de convoi.',
}


def appliquer_enrichissements(records):
    chemin = os.path.join(ICI, 'enrichissements-manuels.json')
    with open(chemin, encoding='utf-8') as fichier:
        enrichissements = json.load(fichier)

    fiches = collections.defaultdict(list)
    for lieu in records:
        for enfant in lieu['enfants']:
            cle = (lieu['id'], norm(enfant['nom']), norm(enfant['prenom']),
                   enfant.get('naissance'), enfant.get('convoi'))
            fiches[cle].append(enfant)

    for ajout in enrichissements:
        cle = (ajout['lieu'], norm(ajout['nom']), norm(ajout['prenom']),
               ajout.get('naissance'), ajout.get('convoi'))
        correspondances = fiches[cle]
        if len(correspondances) != 1:
            raise ValueError(f"Enrichissement de {ajout['prenom']} {ajout['nom']} : "
                             f"{len(correspondances)} fiche(s) trouvée(s) pour {cle}.")
        champs = ajout['ajouts'].copy()
        enfant = correspondances[0]
        if 'sources' in champs:
            champs['sources'] = list(dict.fromkeys(enfant['sources'] + champs['sources']))
        enfant.update(champs)


def main(tsv):
    trains = json.load(open(os.path.join(REPO, 'trains-deportation.json'), encoding='utf-8'))
    convois = set()
    for t in trains['trains']:
        m = re.match(r'^Convoi n° (\d+)(?: \((\d+)\))?$', t.get('numero', ''))
        if t.get('famille') == 'juifs' and m:
            convois.update(filter(None, m.groups()))

    # Enfants déjà présents : (nom, date ISO) et (nom, prénom) sans date.
    connus, connus_sans_date = set(), set()
    for fichier in ('enfants-corpus-pilote.json', 'enfants-avignon.json'):
        for r in json.load(open(os.path.join(REPO, 'docs', fichier), encoding='utf-8')).get('records', []):
            for c in r.get('enfants', []):
                noms = {norm(c.get('nom'))} | {norm(a.split()[-1]) for a in re.split(r'\s*;\s*', c.get('alias') or '') if a}
                iso = iso_existant(c.get('naissance'))
                prenoms = {t for t in norm(c.get('prenom')).split() if len(t) > 1}
                for n in noms:
                    if iso:
                        connus.add((n, iso))
                    elif c.get('convoi') is not None or re.search(r'd[ée]port|arr[êe]t[ée]|raf?l[ée]', c.get('statut') or ''):
                        # fiche sans date d’un enfant déjà connu comme déporté : reconnue par nom + l’un des prénoms.
                        # Une fiche « accueilli » sans date n’absorbe pas un homonyme déporté (ex. Izieu : Charbit, Elert).
                        connus_sans_date.update((n, t) for t in prenoms)

    lieux, deja, sans_date = {}, 0, 0
    for row in csv.DictReader(open(tsv, encoding='utf-8'), delimiter='\t'):
        nom, prenom = casse(row['nom']), (row['prenom'] or '').strip()
        iso, lieu_naissance = naissance(row['naissance'])
        if (iso and (norm(nom), iso) in connus) or any((norm(nom), t) in connus_sans_date for t in norm(prenom).split()):
            deja += 1
            continue
        conv = row['convoi']
        deces = None
        if conv == '86':
            m = re.match(r'^(\d{1,2})\.(\d{1,2})\.(\d{2})\s*[-–]?\s*(.*)$', row['derniere_adresse'].strip())
            if m:
                deces = (date_fr(f"{1900 + int(m.group(3))}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"), m.group(4).strip())
            com, cle = None, 'MORTS EN FRANCE'
        else:
            com = commune(row['derniere_adresse'])
            cle = norm(com) if com else 'INCONNUE'
        if cle not in lieux:
            lieux[cle] = {'commune': com, 'enfants': []}
        e = {'nom': nom, 'prenom': prenom}
        if iso:
            e['naissance'] = date_fr(iso)
        else:
            sans_date += 1
        if lieu_naissance:
            e['lieu_naissance'] = lieu_naissance
        if deces:
            e['devenir'] = f'Mort le {deces[0]}' + (' (tué par balle).' if deces[1].lower() == 'shot' else '.')
        if conv in convois:
            e['convoi'] = int(conv)
        rass = casse(row['rassemblement']) if row['rassemblement'] else ''
        e['statut'] = PARTICULIERS.get(conv, 'Enfant juif déporté de France.') + (f" {'Lieu d’internement' if conv == '86' else 'Lieu de rassemblement'} : {rass}." if rass else '')
        if conv == '78':
            e['statut'] += (' Déporté(e) directement de la gare de Lyon-Perrache vers Auschwitz le 11 août 1944, par le dernier convoi'
                            ' organisé par la Gestapo de Lyon (Klaus Barbie) ; les déportés de ce train venaient pour la plupart de la prison de Montluc.')
        if 'UGIF' in row['derniere_adresse']:
            e['statut'] += ' Dernière adresse connue : un centre d’enfants de l’UGIF.'
        e['sources'] = [SOURCE + f'C{int(conv):02d}.shtml' if int(conv) < 10 else SOURCE + f'C{conv}.shtml']
        lieux[cle]['enfants'].append(e)

    records = []
    for cle, l in sorted(lieux.items(), key=lambda kv: (-len(kv[1]['enfants']), kv[0])):
        com = l['commune']
        if cle == 'MORTS EN FRANCE':
            nom, ident = 'Enfants morts dans les camps d’internement ou tués en France', 'memorial-morts-en-france'
        elif com:
            nom, ident = f"{com} · Enfants déportés (dernière adresse connue)", 'memorial-' + slug(com)
        else:
            nom, ident = 'Enfants déportés · dernière adresse non renseignée', 'memorial-adresse-inconnue'
        rec = {'id': ident, 'name': nom, 'lieu': com or '',
               'categories': ['domicile'],
               'faits': ('Enfants morts dans un camp d’internement français ou tués en France, sans avoir été déportés (Mémorial des enfants de Serge Klarsfeld). '
                         if cle == 'MORTS EN FRANCE' else
                         'Commune ou arrondissement de la dernière adresse connue, d’après le Mémorial des enfants juifs déportés de France '
                         'de Serge Klarsfeld. La rue n’est pas publiée. ' if com else
                         'Le Mémorial des enfants de Serge Klarsfeld ne donne pas de dernière adresse pour ces enfants. ')
                        + 'Fiches à compléter par les plaques, les écoles et les sources locales.',
               'sources': [SOURCE + 'F005.shtml']}
        if com and com.startswith('Paris'):
            rec['paris'] = True
            rec['departement'] = '75'
        point = POINTS.get(com) or POINTS.get(norm(com or '')) or POINTS_JUSTES.get(norm(re.sub(r'^(St|Ste)[ -]', lambda m: 'Saint-' if m.group(1) == 'St' else 'Sainte-', com or '')))
        if point:
            rec['point'], rec['approximate'] = point, True
        l['enfants'].sort(key=lambda c: (norm(c['nom']), norm(c['prenom'])))
        rec['enfants'] = l['enfants']
        records.append(rec)

    ids = collections.Counter(r['id'] for r in records)
    assert not [i for i, n in ids.items() if n > 1], 'identifiants de lieux en double'
    appliquer_enrichissements(records)
    total = sum(len(r['enfants']) for r in records)
    doc = {'version': 1,
           'statut': 'Socle national : enfants du Mémorial de Serge Klarsfeld absents du corpus principal, groupés par commune de dernière adresse.',
           'droits': 'Noms, dates, lieux de naissance et convois : faits historiques. Accord de principe signalé par l’enseignant. Aucune adresse publiée au-delà de la commune.',
           'records': records}
    with open(SORTIE, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    print(f'{total} fiches nouvelles dans {len(records)} lieux ; {deja} enfants déjà présents non dupliqués ; {sans_date} sans date de naissance lisible.')


if __name__ == '__main__':
    main(sys.argv[1])

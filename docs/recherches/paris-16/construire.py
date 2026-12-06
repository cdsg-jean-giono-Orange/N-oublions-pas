# Reconstruit docs/enfants-releve-paris-16.json : python3 docs/recherches/paris-16/construire.py
# amejd16.tsv : relevé AMEJD 16e (commune seulement, sans rue). klarsfeld.txt : correspondances relevées dans le Mémorial des enfants
# (ligne-1, code E certaine / P probable / X homonyme écarté / M mort en France / 0 rien ; convoi~prénom~naissance~lieu~rassemblement~commune).
import json,re,unicodedata,datetime
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPO='../../..'
A=[l.rstrip('\n').split('\t') for l in open('amejd16.tsv')]
K={}
for l in open('klarsfeld.txt'):
    m=re.match(r'^(\d+)([EPXM0])(.*)$',l.strip()); i,code,rest=int(m.group(1)),m.group(2),m.group(3)
    K[i]=(code,rest.split('~') if rest else [])
norm=lambda s:unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
T=json.load(open(REPO+'/trains-deportation.json'))
camps={c['id']:c['nom'] for c in T['camps']}
conv={}
for t in T['trains']:
    m=re.match(r'^Convoi n° (\d+)(?: \((\d+)\))?$',t['numero'])
    if t['famille']=='juifs' and m:
        for n in filter(None,m.groups()): conv[n]=t
MOIS='janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
def fr(iso):
    a,mo,j=map(int,iso.split('-')); return f"{'1er' if j==1 else j} {MOIS[mo-1]} {a}"
def frd(d):
    j,mo,a=map(int,d.split('/')); return f"{'1er' if j==1 else j} {MOIS[mo-1]} {a}"
# plaques (page « établissements scolaires » de l’AMEJD 16e)
LIEUX={
 'paris-16-ecole-41bis-la-fontaine':('École élémentaire de filles · 41 bis rue La Fontaine · Paris 16e','41 bis rue La Fontaine, 75016 Paris','29 mars 2003','ecole'),
 'paris-16-ecole-27-parc-des-princes':('École élémentaire de filles · 27 avenue du Parc-des-Princes · Paris 16e','27 avenue du Parc-des-Princes, 75016 Paris','26 avril 2003','ecole'),
 'paris-16-lycee-claude-bernard':('Lycée Claude-Bernard · Paris 16e','1 avenue du Parc-des-Princes, 75016 Paris','25 avril 2003','ecole'),
 'paris-16-ecole-17-boileau':('École primaire de garçons · 17 rue Boileau · Paris 16e','17 rue Boileau, 75016 Paris','17 mai 2003','ecole'),
 'paris-16-lycee-janson-de-sailly':('Lycée Janson-de-Sailly · Paris 16e','106 rue de la Pompe, 75016 Paris','26 janvier 2005, plaque complétée le 3 mars 2020','ecole'),
 'paris-16-ecole-15-bauches':('École élémentaire de garçons · 15 rue des Bauches · Paris 16e','15 rue des Bauches, 75016 Paris','14 mai 2005','ecole'),
 'paris-16-lycee-moliere':('Lycée Molière · Paris 16e','71 rue du Ranelagh, 75016 Paris','31 janvier 2007','ecole'),
 'paris-16-stele-square-lamartine':('Stèle du square Lamartine · Paris 16e','Square Lamartine, 75016 Paris','26 janvier 2012','plaque'),
 'paris-16-lycee-jean-de-la-fontaine':('Lycée Jean-de-La-Fontaine · Paris 16e','1 place de la Porte-Molitor, 75016 Paris','15 novembre 2017','ecole'),
}
STAT={'E':'élève','AE':'ancien élève','Qr':'habitait le quartier','S':'nommé sur la stèle des tout-petits'}
P={  # index AMEJD -> [(lieu, statut, nom tel qu’inscrit)]
}
def add(i,l,s,n): P.setdefault(i,[]).append((l,s,n))
plaques={
'paris-16-ecole-41bis-la-fontaine':[(20,'E','Annette BOUAZIZ'),(22,'AE','Julie BOUAZIZ'),(21,'AE','Fanny BOUAZIZ'),(135,'AE','Rosa WAISSMANN'),(61,'AE','Ingora GUTTMANN'),(103-1,'E','Josette NELSON')], 
}
VAR={'GUGENHEIM':'GUGGENHEIM','MARXHEIMIER':'MARXHEIMER','WAISSMANN':'WAISSMAN','SZURCK':'SZUREK','FANNY':'FREHA','JANINE':'JEANINE','GISELLE':'GISELE','INGORA':'INGORA'}
def toks(s): return [VAR.get(t,t) for t in re.split(r'[\s\-()?]+',norm(s)) if len(t)>1 and t not in ('OU','ET','PAS')]
P={}; nonplaces=[]
for l in open('plaques.txt'):
    lid,rest=l.strip().split('|',1)
    for ent in rest.split(';'):
        nom,st=ent.rsplit('|',1); t=toks(nom)
        cand=[i for i,a in enumerate(A) if set(toks(a[0]))&set(t) and set(toks(a[1]))&set(t)]
        if len(cand)!=1: nonplaces.append((lid,nom,cand)); continue
        P.setdefault(cand[0],[]).append((lid,st,nom))
print('plaques non rattachées :',nonplaces)
GRAPHIE={40:'FLIEGELMAN',49:'GANELSKY',50:'GANELSKY',52:'GATTEGNO',57:'GUGENHEIM',58:'GUGENHEIM',59:'GUGENHEIM'}
SURV={'NELSON|JOSETTE','NELSON|PIERRE','BRAUN|SAM','FRYDMAN|JACQUES'}
corpus=json.load(open(REPO+'/docs/enfants-corpus-pilote.json'))['records']
exist={}
for r in corpus:
    for e in r.get('enfants',[]): exist.setdefault(norm(e.get('nom')).split()[0] if e.get('nom') else '',[]).append((e,r['id']))
SRC_ENF='https://amejd16e.wordpress.com/enfants/'; SRC_EC='https://amejd16e.wordpress.com/ecoles/'
KL='https://phdn.org/archives/holocaust-history.org/klarsfeld/French%20Children/html%26graphics/C{}.shtml'
# pages Klarsfeld : page = numéro du convoi, sauf convois 43/45 etc. On garde le numéro de page relevé.
enfants=[]; stats={}
for i,a in enumerate(A):
    nom,pre,age,dn,lieu_n,ville=a
    code,k=K[i]
    e={'ligne_amejd':i+1,'nom_amejd':nom,'prenom_amejd':pre,'age_amejd':int(age) if age else None,
       'naissance_amejd':(frd(dn)+(', '+lieu_n.title() if lieu_n else '')) if dn else None,
       'commune_derniere_adresse_amejd':ville.title() if ville else None}
    div=[]
    if code in 'EP' and k:
        cv,kpre,kd,kl,ass,kadr=k
        e['klarsfeld']={'prenom':kpre,'naissance':kd,'lieu_naissance':kl or None,'lieu_de_rassemblement':ass.title(),'commune_derniere_adresse':kadr or None,'source':KL.format(cv)}
        e['convoi']=cv if cv!='80' else '80 (listes 80A à 80D, vers Bergen-Belsen)'
        t=conv.get(cv)
        if t: e['convoi_depart']=fr(t['dateDepart']); e['convoi_destination']=', '.join(camps.get(c,c) for c in t['destinations']); e['convoi_fiche']='trains.html#'+t['id']
        e['concordance']=('certaine : date de naissance identique, nom en variante de graphie' if i in GRAPHIE else 'certaine : nom et date de naissance identiques') if code=='E' else 'probable, à vérifier : même nom et même prénom, date de naissance divergente'
        if i in GRAPHIE: e['klarsfeld']['nom']=GRAPHIE[i]; div.append(f'graphie du nom : {nom} (AMEJD) / {GRAPHIE[i]} (Klarsfeld)')
        if code=='P' and dn and kd and kd!=dn[:6]+dn[8:]: div.append(f'date de naissance : {dn} (AMEJD) / {kd} (Klarsfeld)')
        vn=lambda x:norm(x).replace('-',' ').replace(' FRANCE','').replace('/SEINE',' S/S').replace('BOULOGNE S/S','BOULOGNE').split()[0] if x and x.strip() else ''
        if kl and lieu_n and vn(kl)!=vn(lieu_n) and 'PAS DE LIEU' not in norm(lieu_n): div.append(f'lieu de naissance : {lieu_n.title()} (AMEJD) / {kl} (Klarsfeld)')
        elif kl and lieu_n and norm(kl).startswith('PARIS') and norm(lieu_n).startswith('PARIS') and kl.split()[-1]!=lieu_n.split()[1] and len(kl.split())>1 and len(lieu_n.split())>2 and lieu_n.split()[1].isdigit(): div.append(f'arrondissement de naissance : {lieu_n.title()} (AMEJD) / {kl} (Klarsfeld)')
        if norm(kpre).split()[0][:3]!=norm(pre).split()[0][:3]: div.append(f'prénom : {pre.title()} (AMEJD) / {kpre} (Klarsfeld)')
        if dn and age and t:
            calc=(datetime.date.fromisoformat(t['dateDepart'])-datetime.date(int(dn[6:]),int(dn[3:5]),int(dn[:2]))).days//365.25
            if abs(calc-int(age))>1: div.append(f'âge : {age} ans (AMEJD) / {int(calc)} ans calculés au départ du convoi')
    elif code=='M':
        e['concordance']='non déporté selon Klarsfeld'; e['klarsfeld']={'liste':'« Convoi 86 » : enfants morts dans les camps d’internement français ou tués en France','deces':'2 août 1942, Beaune-la-Rolande','source':KL.format(86)}
        div.append('figure dans le relevé des enfants déportés de l’AMEJD, mais Klarsfeld et la plaque du lycée Janson-de-Sailly indiquent qu’il est mort à l’hôpital de Beaune-la-Rolande')
    elif code=='X':
        e['concordance']='non retrouvé : un homonyme existe chez Klarsfeld mais l’identité ne concorde pas'
        div.append(f'homonyme écarté : {k[1]} né le {k[2]}, convoi {k[0]}')
    else:
        e['concordance']='non retrouvé dans le Mémorial des enfants de Klarsfeld'
        if age and int(age)>=18: div.append(f'{age} ans selon l’AMEJD : au-delà du champ du Mémorial des enfants (moins de 18 ans)')
    if not dn: div.append('date de naissance absente du relevé AMEJD')
    lieux=[{'lieu':l,'nom':LIEUX[l][0],'lien':STAT[s],'nom_inscrit':n} for l,s,n in P.get(i,[])]
    e['lieux_16e']=lieux
    if lieux: e['type_de_lien']='; '.join(sorted({x['lien'] for x in lieux}))
    else:
        b='16' in (lieu_n or '') and 'PARIS' in (lieu_n or '').upper(); v='PARIS 16' in (ville or '').upper()
        e['type_de_lien']=' ; '.join(filter(None,['né dans le 16e' if b else '', 'dernière adresse dans le 16e selon l’AMEJD' if v else ''])) or 'à préciser : ni plaque, ni naissance, ni dernière adresse dans le 16e'
    if norm(nom).split()[0]+'|'+norm(pre).split()[0] in SURV: e['rentre']='oui, selon la page des établissements de l’AMEJD'
    an=dn[6:] if dn else None
    deja=[rid for (x,rid) in exist.get(norm(nom).split()[0],[]) if norm(x.get('prenom')).split()[:1]==norm(pre).split()[:1] and an and an in (x.get('naissance') or '')]
    if deja: e['deja_dans_le_corpus']=deja
    e['divergences']=div
    e['sources']=[SRC_ENF]+([SRC_EC] if lieux else [])+([e['klarsfeld']['source']] if 'klarsfeld' in e else [])
    enfants.append(e); c=e['concordance'].split(' ')[0]; stats[c]=stats.get(c,0)+1
releve={'lot':'Paris 16e','date':'2026-12-06','auteur':'Claude (poste B)','statut':'Relevé de travail pour contrôle. Le corpus commun n’est pas modifié.',
 'methode':'Relevé nominatif de l’AMEJD du 16e (142 lignes) comparé aux 71 pages du Mémorial des enfants de Serge Klarsfeld (11 436 lignes). Correspondance certaine : nom de famille et date de naissance identiques. Probable : même nom et même prénom, date divergente, cohérence familiale (même convoi que les frères et sœurs) ou absence de date. Lien au lieu d’après la page des établissements scolaires de l’AMEJD : élève (E), ancien élève (AE), habitait le quartier (Qr), stèle des tout-petits. Les adresses de domicile ont servi au contrôle et ne sont pas reprises : seule la commune ou l’arrondissement est indiqué.',
 'sources':[SRC_ENF,SRC_EC,'https://phdn.org/archives/holocaust-history.org/klarsfeld/French%20Children/html%26graphics/C22.shtml'],
 'remarques':['La page de l’AMEJD annonce 75 enfants déportés, mais son tableau compte 142 lignes : il inclut des enfants nés dans le 16e et domiciliés ailleurs, et des jeunes de 18 à 24 ans.','La plaque des écoles de la rue de Passy (25 et 29 rue de Passy, 8 rue Chernoviz, 28 mai 2005) est mentionnée sans liste de noms sur le site de l’AMEJD.','Georges Gutman figure sur la plaque du lycée de filles Molière et sur celle de l’école de garçons de la rue Boileau : à vérifier.','Richard Fligelman est inscrit « Roland » sur la liste de 2005 du lycée Janson-de-Sailly et « Richard » sur celle de 2020.'],
 'bilan':stats,
 'lieux':[{'id':k,'nom':v[0],'adresse':v[1],'plaque_inauguree':v[2],'categorie':v[3],'enfants':sum(1 for e in enfants if any(x['lieu']==k for x in e['lieux_16e']))} for k,v in LIEUX.items()],
 'enfants':enfants}
json.dump(releve,open(REPO+'/docs/enfants-releve-paris-16.json','w'),ensure_ascii=False,indent=2)
print(stats); print(sum(1 for e in enfants if e.get('deja_dans_le_corpus')),'déjà dans le corpus:',[(e['nom_amejd'],e['prenom_amejd'],e['deja_dans_le_corpus']) for e in enfants if e.get('deja_dans_le_corpus')])
print('avec lieu 16e:',sum(1 for e in enfants if e['lieux_16e']),'| divergences:',sum(1 for e in enfants if e['divergences']))
for e in enfants:
  if e['concordance'].startswith(('probable','non')): print(' -',e['nom_amejd'],e['prenom_amejd'],'|',e['concordance'][:40],'|',e.get('convoi'),'|','; '.join(e['divergences'])[:150])

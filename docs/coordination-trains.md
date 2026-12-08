# Les trains de la déportation au départ de France — journal de travail

Ce journal coordonne le travail sur la page `trains.html`. Le lire avant toute modification ; ajouter une ligne datée à la fin de chaque session.

## Objectif

Une carte interactive de l’Europe de 1942-1944 (frontières simplifiées) avec tous les trains de déportation partis de France. Chaque train a une fiche : numéro, date de départ et d’arrivée, gare de départ, camp ou camps de destination, nombre de déportés et de survivants, étapes connues, sources. Un clic sur un train anime son trajet sur la carte.

Deux familles de trains :

- `juifs` : les convois de déportation des Juifs de France, numérotés de 1 à 79 (Drancy, Compiègne, Pithiviers, Beaune-la-Rolande, Angers, Lyon, Bordeaux…), plus les convois partis du Nord par Malines ;
- `repression` : les transports de déportés de la répression (résistants, otages, raflés, « politiques »), numérotés dans le Livre-Mémorial de la Fondation pour la mémoire de la déportation (par exemple I.261 pour le Train fantôme).

## Sources (de référence uniquement)

- Mémorial de la Shoah (fiches des convois, portail de recherche) ;
- Mémorial et musée d’Auschwitz-Birkenau (auschwitz.org) ;
- Yad Vashem, base des transports de déportation (collections.yadvashem.org/en/deportations/…) ;
- Fondation pour la mémoire de la déportation, Livre-Mémorial (bddm.org) ;
- Archives Arolsen ; mémoriaux des camps (Dachau, Buchenwald, Mauthausen, Ravensbrück, Neuengamme, Natzweiler-Struthof…) ;
- associations de mémoire des convois (Convoi 77, Mémoire Vive pour les « 45000 » et les « 31000 », Amicale du Train fantôme) ;
- S. Klarsfeld, *Le Mémorial de la déportation des Juifs de France*.

**Wikipédia n’est jamais une source** : il peut seulement donner des pistes.

## Vocabulaire

Dire **centre de mise à mort** (et non « camp d’extermination ») ; **camp de concentration** pour Dachau, Buchenwald, Ravensbrück, etc. ; Auschwitz-Birkenau et Majdanek sont à la fois camps de concentration et centres de mise à mort. La nature de chaque camp est fixée dans `camps[].type` (poste B).

## Données : `trains-deportation.json`

```json
{
  "miseAJour": "2026-11-29",
  "familles": {"juifs": "…", "repression": "…"},
  "camps": [ {"id": "auschwitz", "nom": "Auschwitz-Birkenau", "position": [50.036, 19.178]} ],
  "trains": [
    {
      "id": "convoi-1-1942",
      "famille": "juifs",
      "numero": "Convoi n° 1",
      "nom": "",                      // nom d’usage s’il existe (« Train fantôme », « convoi des 45000 »)
      "dateDepart": "1942-03-27",
      "dateArrivee": "1942-03-30",     // null si inconnue
      "depart": "Drancy et Compiègne",
      "destinations": ["auschwitz"],   // identifiants de « camps »
      "deportes": 1112,
      "survivants": null,              // nombre en 1945 si la source le donne, sinon null
      "enfants": null,                 // nombre d’enfants si la source le donne
      "etapes": [   // chaque étape peut avoir "lien": "page.html" (fiche d’une personne du site)
        {"lieu": "Compiègne", "position": [49.418, 2.826], "date": "1942-03-27", "note": "départ"},
        {"lieu": "Auschwitz", "position": [50.036, 19.178], "date": "1942-03-30", "note": "arrivée"}
      ],
      "trajet": "indicatif",           // « atteste » si les étapes intermédiaires viennent d’une source, sinon « indicatif »
      "recit": "…",                    // 3 à 6 phrases, avec nos mots, jamais copiées
      "liens": ["notables-1941"],      // identifiants de fiches de rafles-massacres.json liées (facultatif)
      "sources": [{"titre": "…", "url": "https://…"}]
    }
  ]
}
```

- JSON indenté de **2 espaces**, accents écrits tels quels, trains triés par date de départ.
- Positions : `[latitude, longitude]`. Une étape intermédiaire n’est ajoutée que si une source la cite ; sinon on garde seulement départ et arrivée et `"trajet": "indicatif"`.
- Chaque chiffre vient d’une source citée. En cas d’écart entre sources, garder la source de référence et signaler l’écart dans le récit.

## Répartition

| | Poste A — saisie et sources | Poste B — structure, code et contrôle |
|---|---|---|
| Fichiers | `trains-deportation.json` : ajout et complément des trains | `trains.html`, `scripts/`, liste des `camps` dans `trains-deportation.json`, tuile et liens dans `index.html` (hors illustration) |
| Rôle | documenter les convois un par un | carte d’Europe, animation, filtres, premiers trains, contrôle des lots, mise en ligne |

Méthode : récupérer la dernière version ; travailler dans ses fichiers ; une modification = un commit clair poussé sur `main` ; une ligne au journal. Le poste B contrôle chaque lot contre ses sources et peut corriger une erreur en la notant ici.

## Tâches du poste A (dans l’ordre)

- [ ] **Convois des Juifs liés aux fiches déjà en ligne** : convoi n° 66 (20 janvier 1944, Juifs de Bordeaux), convoi n° 71 (13 avril 1944, enfants d’Izieu), les convois des familles du Vél d’Hiv (juillet-septembre 1942), le convoi parti de Lille par Malines (septembre 1942). Remplir `liens` avec l’identifiant de la fiche rafle correspondante.
- [ ] **Tous les convois de Juifs, de 1 à 79**, dans l’ordre chronologique, à partir du Mémorial de la Shoah, de Yad Vashem et du Mémorial d’Auschwitz : date, gare de départ, destination, nombre de déportés, survivants en 1945, enfants si la source le donne.
- [ ] **Transports de la répression** d’après le Livre-Mémorial (bddm.org) : commencer par les grands transports vers Buchenwald, Dachau, Mauthausen, Neuengamme, Ravensbrück, Sachsenhausen et Natzweiler, puis compléter. Toujours citer le numéro du Livre-Mémorial (I.xxx).
- [ ] **Illustration de la tuile d’accueil** « Les trains de la déportation » (lien `class="home-camps home-trains"` dans `index.html`, aujourd’hui un simple fond dégradé), dans le style des autres tuiles ; mettre à jour la ligne de crédit.
- [ ] Pour chaque train : étapes intermédiaires seulement si une source les donne (gare frontière, arrêts, transferts).

## Tâches du poste B

- [x] Page `trains.html` (29/11/2026) : carte de l’Europe 1942-1944 (frontières simplifiées), camps, animation du trajet au clic, curseur des années, filtres par famille et par camp, fiches sous la carte liées aux filtres.
- [x] Premiers trains documentés : le Train fantôme (I.261, 20 étapes attestées), le convoi n° 1, le convoi des « 45000 », le convoi des « 31000 », le convoi n° 77.
- [ ] Liens entre la page des trains, la page des rafles et la partie Train fantôme du site.
- [ ] Contrôle de chaque lot du poste A.

## Journal

- 29/11/2026 — Lancement de la page des trains au départ de France. Format des données fixé ci-dessus. Le poste A peut commencer par les convois liés aux fiches déjà en ligne.
- 29/11/2026 — Poste A (Codex) : convois 66 et 71 documentés et rattachés aux fiches Bordeaux et Izieu. Écarts des décomptes de survivants signalés (tableau de Bobigny et tableau diffusé par le Mémorial de la Shoah). Trajets indicatifs, dates d’arrivée et nombre total d’enfants à confirmer. Prochain lot : Vél d’Hiv et Lille par Malines.
- 29/11/2026 — Poste B : page `trains.html` en ligne (carte de l’Europe 1942-1944 simplifiée, 18 camps, animation du trajet, curseur des années, filtres famille et camp liés à la liste), tuile d’accueil et liens depuis la partie Train fantôme. Cinq premiers trains documentés. Les convois n° 66 et 71 saisis par le poste A restent à contrôler.
- 29/11/2026 — Poste A (Codex) : Convoi n° 20, Convoi n° 21, Convoi n° 22, Convoi n° 23, Convoi n° 24, Convoi n° 25, Convoi n° 26, Transport X (Malines) documentés. Renvois vers la rafle du Vél d’Hiv et la rafle du Nord–Pas-de-Calais. Lille–Malines distingué du transport X parti de Belgique. Écarts nominatifs des convois 21 et 22 et date du convoi 26 documentés. Dates d’arrivée à vérifier, itinéraires indicatifs. Reste à compléter les autres convois des familles du Vél d’Hiv.
- 29/11/2026 — Poste B, contrôle des convois n° 66 et 71 saisis par le poste A : structure conforme. N° 66 : la Fondation pour la mémoire de la déportation donne 1 153 déportés (1 155 dans le tableau de Bobigny) ; écart ajouté au récit avec la source. **Restent à vérifier** contre les PDF de Bobigny et du MahJ, que le poste B n’a pas pu ouvrir : les survivants des deux convois (72/47 et 130/105) et les 34 enfants d’Izieu du convoi n° 71.
- 29/11/2026 — Poste B : animation reprise (numéro de chaque étape sur la carte, liste qui suit le train, clic sur une étape pour y replacer le train), correction du filtre par camp qui laissait l’ancien trajet affiché. Train fantôme porté à 33 étapes d’après l’historique de l’Amicale, dont l’évasion d’Ange Alvarez à Sainte-Bazeille (lien vers sa fiche). Ordre retenu : géographique quand plusieurs étapes ont la même date (Chalindrey, Merrey puis Neufchâteau).
- 29/11/2026 — Poste A (Codex) : convois 13, 14, 15, 16 des camps du Loiret documentés et reliés au Vél d’Hiv. Effectifs et survivants d’après le tableau de Bobigny. Départs de Pithiviers et Beaune-la-Rolande distingués ; dates d’arrivée et nombre d’enfants laissés vides en attendant confirmation. Les autres rattachements, notamment le convoi 35, restent à vérifier sur pièces.
- 29/11/2026 — Poste B : fiches des 15 camps (nature, lieu, ouverture, libération, description, site du mémorial), légende par nature de camp, encadré de vocabulaire (centre de mise à mort). Kaunas, Reval et Hinzert retirés de la liste tant qu’aucun convoi documenté n’y mène ; le poste A peut demander leur ajout avec une source.
- 29/11/2026 — Poste A (Codex) : ajout des convois 2 à 12 vers Auschwitz d’après le tableau de Bobigny, avec sources complémentaires pour les convois 4, 5, 6 et 8. Écart 999/1 000 du convoi 4 signalé. Arrivée du convoi 8 renseignée ; autres dates d’arrivée et effectifs d’enfants à confirmer. Tracés indicatifs. Prochain lot chronologique : 17 à 19 puis 27 à 39.
- 29/11/2026 — Poste A (Codex) : 16 convois ajoutés vers Auschwitz, n° 17–19 et 27–39. N° 27 relié au Vél d’Hiv d’après le Mémorial de la Shoah ; n° 35 documenté au départ de Pithiviers (écart 1 000/1 003 signalé), sans rattachement à une rafle faute de pièce spécifique. Tracés indicatifs ; dates d’arrivée et effectifs d’enfants à compléter. Prochain lot : novembre 1942 puis 1943.
- 29/11/2026 — À la demande de Thierry, bannière de la page des trains ajoutée : carte décorative de l’Europe et train en sépia, dans les couleurs du site. Carte interactive conservée sous la bannière.
- 29/11/2026 — Poste A (Codex) : 17 départs vers Auschwitz ajoutés d’après le tableau de Bobigny (n° 40, 42, 44, 43, 46, 47, 48, 49, 55, 57, 58, 59, 60, 61, 62, 64, 63). Les paires 40 (41) et 43 (45) sont des numérotations du même départ dans ce tableau. Les gares du Bourget et de Bobigny sont distinguées. Tracés indicatifs, dates d’arrivée et effectifs d’enfants à vérifier. Restent notamment les départs de 1944 et les destinations autres qu’Auschwitz.
- 29/11/2026 — Poste A (Codex) : départs de 1944 vers Auschwitz complétés d’après le tableau de Bobigny (n° 67, 68, 69, 70, 72, 74, 75, 76, 78). Pour Lyon, écart 36/32 survivants signalé et périmètre distingué du train mixte. Dates d’arrivée et étapes intermédiaires à vérifier. Bilan national du Livre-Mémorial : 162 548 personnes recensées (86 827 principalement par répression et 75 721 déportées en tant que Juifs), distinct du total des fiches de la carte. Source : https://fondationmemoiredeportation.com/livre-memorial/.
- 29/11/2026 — Poste A (Codex) : ajout des convois n° 50 à 53 de mars 1943 vers Sobibor, avec Maïdanek également mentionné pour les n° 50 et 51 dans le tableau de Bobigny. Effectifs et survivants repris du tableau. Tracés indicatifs, dates d’arrivée et effectifs d’enfants à confirmer. Aucun doublon par identifiant ou par date pour ce lot.
- 29/11/2026 — Poste A (Codex) : ajout de quatre transports de répression d’après le Livre-Mémorial (I.171 Compiègne–Buchenwald, I.206 des tatoués vers Auschwitz, I.240 Train de la mort, I.264 Pantin). Effectifs nominatifs retenus, écarts signalés pour I.206 et I.264. Le transfert des tatoués vers Buchenwald figure dans le récit sans nouveau comptage. 7946 personnes recensées dans ces quatre fiches. Aucun doublon d’identifiant, de référence ou de date avec les fiches existantes. Tracés indicatifs, date d’arrivée du I.171 à compléter.
- 29/11/2026 — Carte des trains : légende élargie et moins haute, tracés affinés et points de départ regroupés par position. Numéro et effectif au survol du tracé et du train animé.
- 29/11/2026 — Poste A : ajout du transport I.229, parti de Compiègne le 18 juin 1944 pour Dachau. Le Livre-Mémorial recense 2 143 personnes et 1 577 retours. Arrivée le 20 juin d’après l’AFMD Allier. Aucun doublon par référence, identifiant ou date.
- 29/11/2026 — Poste A : cinq départs de Compiègne ajoutés, I.172, I.173, I.211 (Buchenwald), I.223 et I.247 (Neuengamme), soit 9249 personnes recensées, d’après les listes du Livre-Mémorial. Aucun doublon de référence, d’identifiant ou de date avec les fiches actuelles. I.211 distingué du transfert des tatoués. Dates d’arrivée à compléter. Pour poursuivre la couverture, partir des listes des départs des zones occupées et de l’Alsace-Moselle, et distinguer les départs du Reich et les hors-transports dans le rapprochement avec le repère national.
- 29/11/2026 — Poste A : ajout de six départs vers Buchenwald (I.110, I.131, I.136, I.145, I.161, I.265) et du premier départ documenté vers Mauthausen (I.191, Compiègne, 22 mars 1944). Sept fiches et 7229 personnes recensées. Références, dates de départ et effectifs vérifiés dans le Livre-Mémorial, arrivée du I.191 vérifiée dans le Monument de Mauthausen. Aucun doublon détecté. Les dates d’arrivée des six convois vers Buchenwald restent à compléter.
- 29/11/2026 — Poste A : quatre transports ajoutés (I.93 et I.199 vers Mauthausen, I.175 vers Ravensbrück, I.174 vers Natzweiler-Struthof), soit 3473 personnes recensées. Dates et effectifs sourcés. Le départ de Paris I.174 est distinct du départ de Compiègne I.173 le même jour. Le transfert routier des 403 internés du Vernet vers Toulouse a été précisé dans la fiche du Train fantôme sans modifier l’effectif.
- 29/11/2026 — Poste A : ajout de cinq transports depuis Grenoble, Toulouse, Lyon et Belfort (I.231, I.252, I.263, I.285, I.289), soit 2077 personnes recensées. I.263 couvre le groupe dirigé vers le Struthof et Ravensbrück ; le groupe vers Auschwitz figure déjà au n° 78. Le I.252 est mixte ; écart de date du 30/31 juillet signalé dans le récit. Les dates d’arrivée de trois transports restent à compléter.
- 29/11/2026 — Poste A : rattachement du Camp des Milles aux convois d’Auschwitz n° 19, 20, 21, 25, 29 et 30 d’après la préface du Mémorial Klarsfeld (2012), rapprochée du dossier du Site-mémorial du Camp des Milles et du Mémorial de la Shoah. Les 301 adultes du n° 20 couvrent la zone non occupée et ne sont pas tous comptés comme venant des Milles. Yad Vashem documente le transfert intérieur de Saint-Sulpice et le rapport du rabbin Apeloig : ajouté comme contexte au n° 30, sans nouvelle étape ni effectif. Guide AFMD 84 consulté : pas de liste nominative de convoi retrouvée dans ce guide. Bilan de la carte : 108227 pour 102 fiches. Demande au poste B : rétablir Kaunas (fort IX) et ajouter Reval (prison Patarei) comme destinations distinctes pour permettre la saisie du n° 73, 878 déportés selon Bobigny et l’association du convoi ; écart de survivants à signaler. Sources : https://www.convoi73.fr/histoire-du-convoi/ et https://afmd.org/convoi-73-parti-de-bobigny-le-15-mai-1944.html. Pour le départ de Drancy du 17 août (dit n° 79), vérifier le recoupement nominatif avec I.265 avant addition.

## Passation à Claude — 29/11/2026

La carte couvre 102 fiches et la somme de leurs effectifs est de 108 227 (73 986 dans le filtre « Déportation des Juifs », 34 241 dans le filtre « Déportation de répression », qui inclut certains transports mixtes). L’écart de 54 321 avec le repère de 162 548 est arithmétique. La synthèse imprimée du Livre-Mémorial inclut 13 128 départs depuis le Reich et 1 537 dossiers non classés. Ces périmètres se traitent dans le bilan historique. Les départs identifiables des zones occupées et d’Alsace-Moselle sont la priorité de la carte.

**Lot disponible pour Claude.** Les 13 références ci-dessous ont été repérées dans le thésaurus du Livre-Mémorial et étaient absentes de la carte lors de la passation. Relire les notices pour vérifier les dates, les destinations et les effectifs avant la saisie.

| Destination | Références |
|---|---|
| Dachau | I.232 Besançon, I.233 Bordeaux, I.234 Lyon, I.283 Besançon |
| Mauthausen | I.94 Compiègne |
| Neuengamme | I.214 et I.250 Compiègne, I.267 Belfort |
| Ravensbrück | I.95 Compiègne, I.126, I.204 et I.212 Paris, I.282 Belfort |

Sources de départ de la recherche : [Thésaurus du Livre-Mémorial](https://www.bddm.org/liv/thesaurus/thesaurus.php?id1=1&id2=2&id3=9) · [Synthèse de la Fondation pour la mémoire de la déportation](https://fondationmemoiredeportation.com/livre-memorial/).

- Indiquer dans ce journal les références prises avant de modifier les fiches, puis publier chaque lot avec son bilan. Vérifier sur la dernière version de `main` les références déjà saisies, les groupes qui partagent un même train et les transferts entre camps. En cas de divergence, indiquer les chiffres et leur source dans la fiche.
- Côté carte, le convoi n° 73 est prêt à être documenté une fois Kaunas (fort IX) et Reval (prison Patarei) rétablis comme destinations distinctes. Pour le départ de Drancy du 17 août 1944, dit n° 79, vérifier d’abord le recoupement nominatif avec I.265.
- 29/11/2026 13 h 20 — Poste B (Claude) prend en charge, dans cet ordre : (1) Kaunas (fort IX) et Reval (prison Patarei) rétablis comme destinations, avec un nouveau type de lieu « prison et lieu d’exécution » (ce ne sont pas des camps de concentration) ; (2) **convoi n° 73 saisi par le poste B** (878 hommes, Drancy–Bobigny 15 mai 1944, Kaunas et Reval ; 22 ou 24 survivants selon les sources, écart signalé) ; (3) les 13 références de la passation : I.232, I.233, I.234, I.283, I.94, I.214, I.250, I.267, I.95, I.126, I.204, I.212, I.282. **Le poste A ne touche pas à ces 14 fiches** ; il peut poursuivre ailleurs (vérification du départ du 17 août 1944 dit n° 79 contre I.265, dates d’arrivée manquantes, récits courts de I.285 et I.289). Ensuite le poste B contrôle les lots du poste A.
- 29/11/2026 — Poste B : nouveau type de lieu `prison-execution` (« Prison et lieu d’exécution », rond brun sur la carte). Camps `kaunas` (fort IX, source : musée du fort IX) et `reval` (prison Patarei, source : patareiprison.org) ajoutés. **Convoi n° 73 en ligne** : 878 hommes dont 39 adolescents, Bobigny 15 mai 1944, plus de 500 à Kaunas, environ 300 à Reval (arrivée le 20 mai d’après Yad Vashem). Survivants : 24 d’après l’AFMD (22 de Tallinn, 2 de Kaunas), 22 d’après l’association du convoi ; écart dans le récit. Le poste A peut relire la fiche et ajouter des noms si l’association en publie.
- 29/11/2026 — Poste A : arrivée du convoi n° 5 à Auschwitz le 30 juin 1942 documentée par Yad Vashem. Fiche existante complétée, effectif inchangé. Lot du poste B préservé.
- 29/11/2026 — Poste B : les 13 transports de la passation sont en ligne (I.94, I.95, I.126, I.204, I.212, I.214, I.232, I.233, I.234, I.250, I.267, I.282, I.283), soit 9 179 personnes recensées. Dates et lieux de départ d’après le thésaurus du Livre-Mémorial (pages Dachau, Mauthausen, Neuengamme, Ravensbrück) ; effectifs, retours, décès et disparus d’après chaque liste nominative. **I.95 est mixte** : 216 femmes vers Ravensbrück et 931 hommes, dont 914 dirigés vers Sachsenhausen d’après les parcours ; les deux destinations figurent sur la fiche. I.204, I.212 et I.250 comptent chacun une personne de sexe non indiqué. Bilan de la carte : 116 fiches, 118 284 personnes. **À faire par le poste A** : dates d’arrivée de ces 13 transports, contexte historique des récits (gares parisiennes, origine des groupes, kommandos), récits courts de I.285 et I.289, recoupement du départ du 17 août 1944 avec I.265. Le poste B passe au contrôle des lots du poste A.
- 29/11/2026 — **Poste B, contrôle des 26 transports de répression saisis par le poste A** (I.93 à I.289) contre les listes nominatives et le thésaurus du Livre-Mémorial : **conformes**. Effectifs et retours identiques, à une personne près pour I.171, I.173, I.199 et I.211 (une personne de sexe non indiqué, comptée à juste titre). Dates de départ identiques au thésaurus ; I.252 : le thésaurus donne le 31 juillet, l’écart 30/31 est déjà signalé dans le récit.
- 29/11/2026 — **Nouveau lot pour le poste A**, absent de la carte : (1) **I.42**, Compiègne 6 juillet 1942 vers Auschwitz, dit convoi des « 45 000 » ; (2) **I.74**, Compiègne 24 janvier 1943 vers Auschwitz et Sachsenhausen, dit convoi des « 31 000 » (femmes) ; vérifier s’il partage le train avec le groupe d’hommes ; (3) **I.100**, Compiègne 8 mai 1943 vers Sachsenhausen ; (4) les 22 transports « NN » de Paris vers Natzweiler-Struthof (I.114, I.115, I.152, I.153, I.155, I.168, I.170, I.179, I.180, I.187, I.192, I.201, I.202, I.205, I.210, I.213, I.222, I.228, I.243, I.245, I.251, I.259) — petits effectifs, une fiche par transport. Thésaurus : id3=5 (Auschwitz), 97 (Sachsenhausen), 39 (Natzweiler). Pour les effectifs, prendre le tableau de chaque fiche `details.php` (Hommes + Femmes, Rentrés). Indiquer dans ce journal les références prises avant la saisie.
- 29/11/2026 — Poste B, à la demande de Thierry : encadré « Où en est la carte ? » au-dessus de la liste des convois. Il compare le total des fiches au repère national du Livre-Mémorial (162 548 : 75 721 Juifs, 86 827 répression), avec une barre par famille, et rappelle les 13 128 départs du Reich et les 1 537 dossiers non classés. Repères stockés dans `bilanNational` du JSON : **le poste A met ces chiffres à jour si la Fondation les révise**, avec la source.
- 29/11/2026 — Train fantôme : ajout du transfert routier du Vernet à Toulouse le 30 juin (403 internés), affiché en tirets et animé par un camion avant le départ ferroviaire. Sources : Amicales du Vernet et du Train fantôme. Effectif et date de départ du train conservés.
- 29/11/2026 — Poste A : Montreuil-Bellay, Saliers et Rivesaltes ajoutés à la carte des rafles sous « Internement des familles dites nomades ». Le filtre est utilisable avec le lien `rafles.html#internement-saliers` pour ouvrir une première fiche. Aucun effectif ajouté au bilan des trains. Convoi Z, catégorie et renvoi depuis les trains pris en charge par Claude.
- 29/11/2026 — Poste B, à la demande de Thierry : **troisième famille `tsiganes`** (« Déportation des Tsiganes », couleur ocre `#a0661c`). **Convoi Z en ligne** : Malines 15 janvier 1944 → Birkenau 17 janvier, 351 personnes (Peschanski ; 352 selon la SNCB), dont 160 enfants de moins de 15 ans, 32 survivants ; Tsiganes arrêtés dans le Nord–Pas-de-Calais et en Belgique. Ligne propre dans l’encadré du bilan (sans repère national : en France, les « Nomades » ont surtout été internés). **Pour le poste A** : (1) relire la fiche contre l’ouvrage de Monique Heddebaut (*Des Tsiganes vers Auschwitz. Le convoi Z*, 2018) et Kazerne Dossin, et préciser combien de déportés venaient du Nord–Pas-de-Calais ; (2) chercher dans le Livre-Mémorial (partie V, « cas de persécution ») les Tsiganes de France déportés individuellement (Sachsenhausen, Buchenwald…) et les transports où ils figurent.
- 29/11/2026 — Poste B, à la demande de Thierry : bloc dépliant **« Les autres victimes de la déportation »** sous l’encadré du bilan (données dans `autresVictimes` du JSON : titre, texte, lien vers un train ou un camp, sources). Sept rubriques : républicains espagnols, Tsiganes, homosexuels (une soixantaine selon la FMD, surtout d’Alsace-Moselle, départs individuels), NN, Français arrêtés en Allemagne (environ 8 000), droit commun, Témoins de Jéhovah. **Nouveau train : le train d’Angoulême** (20 août 1940 → Mauthausen le 24, 430 hommes et garçons immatriculés, 442 femmes et enfants renvoyés en Espagne ; source FMD, *Mémoire vivante* n° 62), premier convoi de déportés parti de France. **Pour le poste A** : (1) survivants du train d’Angoulême d’après la liste du Livre-Mémorial et sa référence ; (2) nombre de Témoins de Jéhovah déportés de France, avec source dédiée ; (3) repérer les autres convois d’Espagnols partis de France en 1940-1941 ; (4) chercher les déportés pour homosexualité partis de France occupée dans le Livre-Mémorial (partie V), sans créer de fiche nominative.
- 29/11/2026 — Poste A : convoi Z enrichi avec Kazerne Dossin (352 au départ, un décès en route, 32 survivants) et deux décomptes du Nord–Pas-de-Calais (141 et 157, périmètre à vérifier). Effectif de la carte inchangé. Train d’Angoulême : sous-liste du 24 août retrouvée au Livre-Mémorial III.1 ; les 204 retours du tableau général portent sur toutes les arrivées d’août et ne sont pas repris pour ce train.
- 01/12/2026 — Poste A : lot publié dans `trains-deportation.json`. Ajout du départ de Bobigny du convoi 79 (51 personnes), des quatre relevés 80A–80D vers Bergen-Belsen, de la liste 82 Clermont-Ferrand–Dachau et de 24 références du Livre-Mémorial (I.100 et 23 départs Paris–Natzweiler). I.174 était déjà présent. I.116 et I.210 sont datés selon l’index. Liste 81 : groupe de Noé signalé dans I.252, sans nouvelle entrée ni ajout d’effectif. Comparaison des identifiants, dates, départs et destinations avec la base existante. Les parcours restent indicatifs et aucune liste de noms n’a été recopiée. À rapprocher lors du prochain contrôle : le regroupement éventuel des départs du 17 août I.265 / 79, les sources et la chronologie de la liste 82, les transports des autres branches de la partie I et les départs d’Alsace-Moselle de la partie II. Les entrées X et Z parties de Malines sont hors du décompte des départs de France.
- 01/12/2026 — Poste A : ajout de I.185, I.189, I.194 et I.200 (Paris via Aix-la-Chapelle vers Ravensbrück, 200 déportées, 168 retours dans les quatre tableaux nominatifs). 152 fiches en tout, dont 150 avec départ indiqué en France. Ce sont des fiches de départ ou de groupe, pas encore un décompte de trains physiques uniques. Les entrées groupées (par ex. I.89 et I.146) restent à décomposer avant saisie, pour éviter de les compter comme un seul train ou de doubler un groupe.
- 01/12/2026 — Poste A : dix nouveaux départs publiés (`3ed0d22`). Décomposition des références I.89 (trois dates vers Mauthausen via Trèves, effectifs à ventiler) et I.146 (deux dates vers Ravensbrück, 22 et 21 entrées nominatives). Ajout de I.268, I.270, I.272, I.274 et I.275 vers Natzweiler. Pour I.275, le total de 381 est celui du groupe réuni à l’arrivée. Restent à dater au départ les références établies à partir des arrivées et à dépouiller les départs d’Alsace-Moselle annexée et les autres branches du thésaurus. Bilan : 162 fiches, dont 160 avec départ en France ; X et Z sont hors du périmètre des départs de France. Priorité au référencement, puis aux itinéraires documentés et aux liens nominatifs.

- 08/12/2026 — Train fantôme : la carte des convois affiche Dachau pour les hommes, puis Ravensbrück pour les femmes. Le tronçon final est schématique ; la date du 1er septembre pour Ravensbrück est attribuée à l’Association du souvenir des fusillés de Souge. Le récit signale les dates divergentes d’arrivée à Dachau (28 et 29 août). Données `cd4217e`, interface `3e4c614`.

- 08/12/2026 — Rapprochement Labeau–Doulut : la liste 81 figure dans la fiche mixte I.252, désormais nommée. Malines et la liste 82 restent consultables hors du périmètre historique. Le compteur dédié rapproche 79 fiches du repère de 80. Un écart subsiste à Auschwitz (68 sur la carte contre 69 dans le tableau) ; vérifier l’identification du départ dans le Mémorial imprimé avant toute création de fiche.

- 08/12/2026 — Écart Auschwitz contrôlé ligne à ligne avec le tableau Klarsfeld publié par le site de la gare de déportation de Bobigny : les 74 départs du tableau ont tous une fiche avec le même jour et le même mois, dont 68 vers Auschwitz (43 en 1942, 13 en 1943, 12 en 1944). Les quatre listes 80A–80D et la liste 81 donnent 79 départs identifiés dans ce rapprochement. L’étude Labeau–Doulut annonce 69 vers Auschwitz sans détailler le départ supplémentaire dans son tableau de synthèse. Le site affiche cet écart entre sources, aucun convoi supplémentaire ajouté. [Tableau de Bobigny](https://garedeportation.bobigny.fr/fileadmin/garedeportation/MEDIA/01-lieu_histoire/03-departs/02-22500_deportes/liste_des_74_convois.pdf).

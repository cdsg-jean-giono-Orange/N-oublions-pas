# Rafles et villages martyrs — journal de travail

Ce journal sert à coordonner le travail entre les personnes et les outils qui complètent cette partie du site. Le lire avant toute modification, et y ajouter une ligne datée après chaque session.

## Objectif

Nouvelle tuile sur l’accueil : **« Rafles et villages martyrs »**. Elle ouvre une page à part (`rafles.html`) avec :

- une carte de la France de 1940 à 1944, comme celle des Justes (fond OpenStreetMap sépia, zones de l’époque, curseur des années) ;
- une punaise par événement : rafle de Juifs, massacre de civils (« village martyr »), exécution d’otages, rafle de représailles ;
- pour chaque événement, une fiche : date, lieu, ce qui s’est passé (récit court rédigé avec nos propres mots), nombre de victimes, sources ;
- **les noms des victimes, aussi complets que possible**. Quand la liste est trop longue pour être reprise tout de suite (Vél d’Hiv, Oradour…), la fiche donne le lien vers la liste publiée et indique où en est la saisie.

## Où sont les données

- `rafles-massacres.json` : un objet `{"evenements":[…]}`. Chaque événement :

```json
{
  "id": "izieu-1944",
  "type": "rafle",            // rafle | massacre | otages | represailles
  "titre": "Rafle des enfants d’Izieu",
  "date": "1944-04-06",       // date de début, AAAA-MM-JJ
  "dateFin": null,            // si l’événement dure plusieurs jours
  "commune": "Izieu",
  "departement": "01",
  "position": [45.65, 5.64],  // latitude, longitude de la commune
  "victimes": "44 enfants et 7 adultes arrêtés ; 42 enfants et 5 adultes assassinés à Auschwitz…",
  "nombre": 51,               // nombre principal affiché sur la punaise
  "recit": "…",               // 3 à 6 phrases, rédigées avec nos mots, jamais copiées
  "sources": [{"titre":"…","url":"…"}],
  "listeNoms": {"titre":"…","url":"…"},   // liste publiée, si elle existe
  "noms": [],                 // voir ci-dessous
  "etatNoms": "complet"       // complet | partiel | a-saisir | aucune-liste
}
```

- Champs facultatifs : `"enfants": 44` (nombre d’enfants concernés) avec `"enfantsNote": "enfants arrêtés, tous assassinés"` (arrêtés, tués, déportés ou sauvés : toujours préciser).
- **Lieu recensé** (entrée courte, pour couvrir toute la carte sans rédiger une fiche complète) : mêmes champs, avec `"niveau": "recense"` ; `titre`, `recit`, `noms` et `etatNoms` deviennent facultatifs. Exemple :

```json
{"id": "exemple-1944-06-10", "niveau": "recense", "type": "massacre", "date": "1944-06-10", "commune": "Commune", "departement": "00",
 "position": [45.0, 2.0], "nombre": 12, "victimes": "12 civils fusillés", "sources": [{"titre": "Source de référence", "url": "https://…"}], "annee": 1944}
```

- Mise en forme du fichier : JSON indenté de **2 espaces**, caractères accentués écrits tels quels (pas de `\u00e9`), événements triés par date. Garder cette mise en forme évite de réécrire tout le fichier à chaque modification et les conflits entre postes.
- Format d’un nom : `{"nom":"NOM","prenom":"Prénom","age":12,"precision":"déporté, assassiné à Auschwitz"}`. Seuls `nom` et `prenom` sont obligatoires.

## Règles

1. **Chaque chiffre et chaque nom vient d’une source publiée**, citée dans `sources` ou `listeNoms`. Pas de chiffre de mémoire.
2. **Seules des sources de référence sont citées** : Mémorial de la Shoah, Yad Vashem, Chemins de mémoire (ministère des Armées), services de l’État (préfectures, archives départementales), Maison d’Izieu, Centre de la mémoire d’Oradour, Maitron des fusillés, AJPN, sites des communes, des musées et des mémoriaux, travaux d’historiens. **Wikipédia n’est jamais une source** : il sert seulement à repérer des pistes. Le site n’affiche aucune source Wikipédia, et un événement qui n’a que Wikipédia comme source n’apparaît pas.
3. Quand les sources divergent, garder le chiffre de la source de référence et signaler l’écart dans `victimes` (« 124 selon la Maison du souvenir, 126 selon d’autres décomptes »).
4. Les récits sont rédigés avec nos mots ; aucune phrase copiée.
5. Les noms sont recopiés exactement comme dans la liste source (orthographe, accents), puis relus.
6. Ne jamais publier de photo d’une victime identifiable sans source et sans crédit.

## Répartition du travail (29/11/2026)

Deux postes travaillent en parallèle. Pour ne jamais se gêner, chacun ne modifie **que ses propres fichiers**.

| | Poste A — saisie et sources | Poste B — structure, code et contrôle |
|---|---|---|
| Fichiers | `rafles-massacres.json` (fiches existantes et lieux recensés), illustration de la tuile (image et ligne de crédit dans `index.html`) | `rafles.html`, le reste de `index.html`, `scripts/`, `justes-*.json` ; dans `rafles-massacres.json`, uniquement l’ajout de nouvelles fiches détaillées |
| Rôle | saisir les noms, trouver les sources de référence, vérifier les chiffres, recenser tous les lieux | page, carte, filtres, liens avec les Justes, nouvelles fiches détaillées, contrôle et mise en ligne |

Le journal est commun : chaque poste y ajoute une ligne datée à la fin de chaque session.

**Méthode à chaque session**
1. Récupérer la dernière version du dépôt avant de commencer.
2. Travailler uniquement dans ses fichiers.
3. Lancer `python3 scripts/verifier-rafles.py` : aucune ERREUR ne doit rester ; regarder les AVERTISSEMENTS.
4. Une modification = un commit au message clair, poussé directement sur `main`.
5. Ajouter une ligne au journal (ce qui a été fait, ce qui reste, les doutes).

## Tâches du poste A (dans l’ordre)

- [x] **Sources de référence** pour les six fiches qui ne citaient que Wikipédia (fait par le poste A le 29/11/2026 ; reste à supprimer les liens Wikipédia d’Argenton et Valréas et à vérifier le décompte d’Argenton) : `affiche-rouge-1944`, `argenton-1944`, `mussidan-1944`, `valreas-1944`, `bucheres-1944`, `saulx-1944`. Ajouter une source de référence, corriger le chiffre si elle en donne un autre, puis supprimer la source Wikipédia. La fiche réapparaît d’elle-même.
- [ ] **Recensement de tous les lieux** (carte complète) : parcourir mois par mois la liste Wikipédia des massacres allemands en France comme simple liste de pistes (https://fr.wikipedia.org/wiki/Liste_de_massacres_perp%C3%A9tr%C3%A9s_par_les_forces_allemandes_en_France_durant_la_Seconde_Guerre_mondiale). Pour chaque lieu, chercher une source de référence ; si elle existe, ajouter un **lieu recensé** (`"niveau": "recense"`) avec le chiffre de cette source. Commencer par 1944, puis les autres années. Même travail pour les rafles de Juifs, à partir des lieux d’arrestation donnés par le Mémorial de la Shoah et le Mémorial de la déportation des Juifs de France (Klarsfeld). Indiquer au journal jusqu’où la liste a été traitée.
- [ ] **Enfants** : compléter `enfants` et `enfantsNote` sur les autres fiches quand une source de référence donne le chiffre (Oradour, Buchères, Bordeaux, zone libre…). Recenser les rafles de maisons d’enfants (OSE, UGIF, colonies) avec leur source.
- [ ] **Noms, listes courtes d’abord** : `nantes-1941` (16), `chateaubriant-1941` (27), `dun-les-places-1944` (27), `affiche-rouge-1944` (22), `sainte-catherine-1943` (86), `ascq-1944` (86), `tulle-1944` (99 pendus), `maille-1944` (124). Recopier exactement la liste publiée, la citer dans `listeNoms`, passer `etatNoms` à `complet` ou `partiel`.
- [ ] **Rafles de Juifs** : rechercher les noms dans le Mémorial de la déportation des Juifs de France (Klarsfeld) ou la base de Yad Vashem, par convoi et lieu d’arrestation. Pour le Vél d’Hiv (13 152 personnes) et les très grandes rafles, ne reprendre la liste que si une source publiée la donne en entier ; sinon garder le lien.
- [ ] **Illustration de la tuile d’accueil** « Rafles et villages martyrs », dans le même style que les six autres tuiles. Remplacer le `src` de l’image du lien `class="home-camps home-rafles"` dans `index.html` et mettre à jour la ligne `home-illustration-credit` (aujourd’hui : photo provisoire d’Oradour-sur-Glane, Thérèse Gaigé, CC0). Ne rien modifier d’autre dans `index.html`.

## Tâches du poste B

- [x] Page `rafles.html`, carte, curseur des années, fiches, recherche (29/11/2026).
- [x] Script de contrôle `scripts/verifier-rafles.py` (29/11/2026).
- [x] Liens entre les deux parties du site : fiches Vél d’Hiv, Vénissieux et Nice 1943 → Justes filtrés par réseau ; filtre réseau des Justes → fiche de la rafle (29/11/2026).
- [x] Règle « pas de Wikipédia » appliquée par la page ; filtre et compteur des enfants ; affichage des lieux recensés en petites punaises et en liste (29/11/2026).
- [x] Contrôle du lot du 29/11 (6 sources + 4 lieux recensés) : voir le journal.
- [ ] Vérifier chaque saisie du poste A contre sa source avant de la considérer comme acquise (contrôle par échantillon : au moins 10 noms par liste, et tous les chiffres).
- [ ] Ajouter des événements manquants, après accord du responsable du projet (une ligne au journal pour chaque ajout).

## Journal

- 29/11/2026 — Lancement. Choix des quatre catégories (rafles de Juifs, villages martyrs, otages, représailles), page à part avec carte et curseur des années. Format des données fixé ci-dessus.
- 29/11/2026 — Première version en ligne : `rafles.html`, 36 événements (14 rafles de Juifs, 11 massacres de civils, 8 exécutions d’otages et de prisonniers, 3 rafles de représailles), tuile sur l’accueil. Liste complète des noms pour Izieu (51 personnes, d’après Yad Vashem et S. Klarsfeld). Écarts de chiffres signalés dans les fiches (Bordeaux, Saint-Claude, Murat, Marseille).
- 29/11/2026 — Poste B : répartition du travail écrite ci-dessus, script `scripts/verifier-rafles.py` (0 erreur, 8 avertissements : 6 fiches à sourcer hors Wikipédia, 2 récits courts), liens rafles ↔ Justes. Le poste A peut commencer par les sources des six fiches.
- 29/11/2026 — Poste A, lot sources : ajout d’une source de référence aux six fiches initialement fondées sur Wikipédia. Valréas : 51 fusillés au mur d’après le ministère de la Culture, écart avec 53 signalé. Mussidan : périmètre des 52 otages précisé. Le décompte d’Argenton et les listes nominatives restent à vérifier. Les six illustrations d’accueil précédentes ont été rétablies à la demande de Thierry, avec les crédits repliés.
- 29/11/2026 — Poste B : Wikipédia retiré de l’affichage (les six fiches, désormais sourcées par le poste A, restent publiées ; leurs liens Wikipédia ne s’affichent plus et peuvent être supprimés), champ `enfants` (6 fiches renseignées : Vél d’Hiv 4 115, Vénissieux 108, Lille 73, Izieu 44, UGIF 232, Maillé 48), format des lieux recensés, nouvelle fiche `signes-1944` (Vallon des Martyrs, source préfecture des Bouches-du-Rhône). Le poste A peut lancer le recensement des lieux.
- 29/11/2026 — Poste A (Codex), premier lot de lieux recensés, du 3 mars au 2 avril 1944, couverture partielle : les-crottes-1944, brantome-1944-03-26, la-bachellerie-1944-03-30, rouffignac-1944. Ajout sur la carte avec les notices de référence. Brantôme limité à l’événement du 26 mars et aux 26 victimes commémorées, dont 25 otages. Liens Wikipédia d’Argenton et de Valréas retirés. Bilan d’Argenton et suite du recensement à vérifier.
- 29/11/2026 — Poste B, contrôle du lot du poste A (6 sources, 4 lieux recensés). Conformes : Affiche rouge, Les Crottes (15, préfecture de l’Ardèche), Brantôme (25 otages, 26 noms), Rouffignac (6), Mussidan (52), Valréas (51, ministère de la Culture). Corrigés : **vallée de la Saulx** (la préfecture cite cinq communes, dont Trémont-sur-Saulx, et non quatre) ; **Argenton** (la source donne 67 morts au total mais pas la répartition 56/11 : texte réécrit) ; **Buchères** (le lien du rapport communal est cassé : remplacé par l’office de tourisme, qui donne 67 victimes, écart avec 68 signalé) ; **La Bachellerie** (la notice dit 13 mais nomme 14 victimes : écart signalé). Affiche rouge : précision ajoutée (25 fusillés ce jour-là dont 22 du groupe ; O. Bancic guillotinée à Stuttgart le 10 mai 1944). Règle ajoutée : le poste B peut corriger une erreur relevée au contrôle, en le notant ici.
- 29/11/2026 — Poste B : catégorie `internement` du poste A reprise telle quelle (j’avais préparé `nomades`, abandonné). Vérificateur adapté : pour `type: internement`, `etatNoms` et `noms` facultatifs, `nombre` à `null` toléré (avertissement « nombre d’internés à sourcer »). **Suite pour le poste A** : sourcer le nombre d’internés des trois camps, puis compléter les autres camps (Jargeau, Arc-et-Senans, Poitiers route de Limoges, Mulsanne, Linas-Montlhéry, Coudrecieux, Moisdon-la-Rivière, Lannemezan, etc. ; une trentaine en tout, près de 6 700 internés d’octobre 1940 à mai 1946 selon le Mémorial de la Shoah). La fiche du convoi Z (page des trains) renvoie vers ces camps.
- 07/12/2026 — Codex, Lyon 5e : quatre élèves de Gerson (Claude, Jacques et Josiane Halimi, Edmond Sandman) reliés au domicile du 5 place de la Baleine, à la séquestration à l’Antiquaille et au convoi 77. L’Antiquaille est un lieu de séquestration où ont été regroupés des enfants arrêtés en plusieurs lieux. Plaque scolaire et plaque de l’Antiquaille attestées. Sources et contrôle du corpus dans le [relevé Rhône](recherches/rhone-enfants-justes-2026-12-07.md).

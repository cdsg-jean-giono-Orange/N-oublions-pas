# Relais pour le poste A (saisie et sources) — 6 décembre 2026, soir

À lire avant toute intervention, avec `docs/journal-transmission-ia.md` (règles générales) et `docs/chantier-enfants-paris.md` (journal commun du chantier Enfants). Dépôt de référence : `cdsg-jean-giono-Orange/N-oublions-pas`, branche `main`. Récupérer la dernière version avant de travailler : le poste B et Codex ont poussé de nombreux commits aujourd’hui.

## 1. Où en est le chantier Enfants

| Fichier | Contenu | Fiches |
|---|---|---|
| `docs/enfants-corpus-pilote.json` (v12) | Corpus principal : écoles, plaques, stèles, Izieu, refuges ; 16ᵉ intégré aujourd’hui | 1 653 |
| `docs/enfants-avignon.json` | Lot Avignon (Cherkasky–Marcou, convoi 71) | 8 |
| `docs/enfants-memorial.json` (v1) | **Socle national** : enfants du *Mémorial des enfants juifs déportés de France* (Serge Klarsfeld) absents du corpus principal, groupés par **commune ou arrondissement de la dernière adresse** | 9 769 |
| `docs/enfants-paris-20.json` | Lot Codex : écoles du 20ᵉ et rattachements de fiches du socle (`biographies`) | — |

Total en ligne : environ **11 430 fiches** (page `enfants.html`, compteur « fiches nominatives »).

**Le socle national** a été relevé intégralement (pages C01 à C86 du Mémorial, 11 335 lignes) avec l’accord de principe signalé par l’enseignant. Le relevé brut contient les adresses complètes : il **n’est pas dans le dépôt** et ne doit jamais y entrer. Seule la commune ou l’arrondissement est publié. Script reproductible : `docs/recherches/memorial-enfants/construire.py`.

Particularités du Mémorial à connaître :
- numéros 1 à 79 : convois reliés à la fiche Trains ;
- 80 : Bergen-Belsen (3 mai, 23 et 25 juillet 1944) ; 81 : Toulouse (30 juillet 1944) ; 82 : Clermont-Ferrand (22 août 1944) ; 84 : Nord et Pas-de-Calais par Malines ; 85 : noms absents des listes de déportation ;
- **86 : enfants morts dans les camps d’internement français ou tués en France, non déportés** (lieu à part « Enfants morts dans les camps d’internement ou tués en France », avec la date du décès).

## 2. Ce qui a changé sur le site aujourd’hui

- **Section « Ils ont été sauvés »** sur `enfants.html` (bouton en haut de page) : chiffre de référence (84 % des enfants juifs de France ont échappé à la déportation, selon Serge Klarsfeld), enfants cachés ou protégés (65) et enfants revenus de déportation (5 : Sam Braun, Jacques Frydman, Pierre et Josette Nelson, Sarah Palombo). La liste se remplit automatiquement à partir des fiches.
- **Filtres de la carte appliqués à chaque enfant** : un enfant arrêté, interné ou déporté ne compte plus parmi les « sauvetages » même si son lieu est un refuge (Izieu).
- **Cartes** : fond OpenStreetMap France ; ligne de démarcation officielle (Département de l’Ain, Licence Ouverte) sur les pages Enfants et Rafles ; plaques de Paris Data rétablies (335 plaques parisiennes).
- **Sources** : l’encadré de la page Enfants cite désormais toutes les sources utilisées (Klarsfeld, AMEJD, Convoi 77 et Comité Tlemcen, Maison d’Izieu, Drancy, AJPN, Journal officiel, Paris Data, Département de l’Ain).
- **Mémo** lit les quatre fichiers ci-dessus et les rattachements scolaires des lots.

## 3. Répartition en cours

- **Poste B (Claude)** : enfants juifs sauvés (lot réservé le 6 décembre au soir). Contrôle des lots des autres postes. Le Marais (3ᵉ et 4ᵉ) est libéré pour Codex.
- **Codex** : Paris 20ᵉ (en cours, plusieurs séries poussées), puis 19ᵉ.
- **Poste A — proposé, à annoncer dans le journal commun avant de commencer** :
  1. **Enfants sauvés — repris par le poste B le 6 décembre au soir, ne pas commencer** : enrichir la section « Ils ont été sauvés ». Sources : *Mémorial des 3 943 rescapés juifs de France* (Doulut, Klarsfeld, Labeau, 2018) pour marquer les enfants **revenus** (champ `retour`) ; dossiers de Justes parmi les Nations (Comité français pour Yad Vashem) et maisons de l’OSE pour les enfants **cachés**. Un enfant sauvé n’a pas forcément de fiche aujourd’hui : créer la fiche dans le lieu de sauvetage (catégorie `refuge`), jamais dans le socle des déportés.
  2. **PACA, en commençant par le Vaucluse** : Avignon restant (Louis Baumel, Albert Blonstein, Jacques Yaffé, famille Benhaim, enfants protégés), puis Marseille (217 fiches dans le socle), Nice (141), Saint-Martin-Vésubie (62). Rattacher les fiches du socle aux plaques et écoles (AMEJD des Alpes-Maritimes, page des plaques de la Ville de Nice, AMEJD du Vaucluse).
  3. **Cas à vérifier** :
     - Georges Charbit et Rose Elert, « accueillis à Izieu » sans date, ont chacun un homonyme déporté dans le Mémorial (Charbit né le 8 novembre 1931, convoi 72 ; Rose Elert née le 9 septembre 1924, par Malines) : même personne ou non ? (sources de la Maison d’Izieu) ;
     - Charles Frydman né le 16 décembre 1936, inscrit dans les convois 21 et 69 ;
     - 84 fiches du socle sans date de naissance lisible ;
     - les fiches écartées du 16ᵉ (André Bernheim, Claude Brunschwig, Jacques Maduro : 19-20 ans ; Madeleine Frydman : homonyme écarté ; Juliana Rajcyn : non retrouvée ; Klaus Rotter : mort à Beaune-la-Rolande, non déporté).

## 4. Comment rattacher une fiche du socle à une école (méthode Codex, 20ᵉ)

Ne pas dupliquer l’enfant. Dans un fichier de lot (`docs/enfants-<ville-ou-arrondissement>.json`) :
- `records` : les lieux (écoles, plaques), avec adresse de l’établissement, catégories, faits, sources, `enfants: []` ;
- `biographies` : `{ "<id du lieu du socle, ex. memorial-paris-20e>": { "<Prénom Nom>": { "lieux_associes": ["<id de l’école>"], "scolarite": "…", "sources": [ … ] } } }`.

Puis, **obligatoirement** :
- charger le fichier dans `enfants-carte.js` (liste `Promise.all`) **et** dans `notices_enfants()` de `assistant_justes.py` (Mémo) ;
- augmenter le numéro de version `enfants-carte.js?v=N` dans `enfants.html` si le script change ;
- lancer `python3 scripts/verifier-trains.py` (0 erreur) et `python3 scripts/diagnostic-memo.py` (aucune ligne `VIDE`).

## 5. Règles qui restent valables

- Sources dédiées : Mémorial de la Shoah, Yad Vashem, FMD / Livre-Mémorial, Arolsen, AMEJD, Klarsfeld, archives départementales. **Wikipédia n’est pas une source finale.**
- **Aucune adresse de domicile publiée** : commune ou arrondissement seulement ; adresse d’établissement pour les écoles et les plaques.
- Vocabulaire : « camp de concentration », « centre de mise à mort ».
- Aucun nom lié à une IA dans les documents destinés aux collègues.
- Distinguer trouvé, vérifié, intégré, publié. Annoncer un lot dans `docs/chantier-enfants-paris.md` avant de le commencer ; le clore au format du § 6 du journal de transmission, avec les compteurs avant et après.
- Poussées directes sur `main`, historique de commits clair.

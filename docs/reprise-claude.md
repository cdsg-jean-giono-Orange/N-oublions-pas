# Reprise de Claude — journal à lire en début de session

Dernière mise à jour : 6 décembre 2026, 14 h 45. Rédigé par Claude (poste B) à la fermeture de deux sessions qui n’ont pas pu écrire sur le dépôt CDSG.

## 1. Pourquoi ce journal
La session précédente était rattachée à l’ancien dépôt `thierryarmant/n-oublions-pas`. Après le transfert vers `cdsg-jean-giono-Orange/N-oublions-pas`, elle ne pouvait plus pousser : les deux dépôts ont le même nom et ne peuvent pas cohabiter dans une même session. Le travail a donc été livré à Thierry sous forme de fichier `lot-claude-2026-12-06.mbox` (4 commits, dont celui qui ajoute ce journal).

**Première action de la nouvelle session** : si ce journal n’est pas encore dans `main`, appliquer le lot joint par Thierry (`git am lot-claude-2026-12-06.mbox` sur `main` à jour ; les 7 avertissements « trailing whitespace » viennent des champs vides du relevé AMEJD et sont sans gravité). En cas de conflit, il porte sur les journaux (`docs/chantier-enfants-paris.md`) : garder les deux versions. Puis lancer `python3 scripts/verifier-trains.py` (0 erreur attendue) et `python3 scripts/diagnostic-memo.py` (aucune ligne `VIDE`), et pousser sur `main` (Thierry veut des poussées directes, sans branche ni pull request, avec un historique de commits clair).

## 1 bis. Accès au dépôt : erreurs à ne pas refaire
- **Constat du 6 décembre, 14 h 40** : Thierry est administrateur de `cdsg-jean-giono-Orange/N-oublions-pas` et le dépôt figure en écriture dans la liste des dépôts accessibles à Claude. Pourtant la poussée a été refusée (403 « Claude doesn't have GitHub access… »).
- **Cause** : la session vérifie l’accès une seule fois, quand le dépôt est rattaché, et garde cette réponse. Rattacher le dépôt de nouveau ne relance pas la vérification. Réinstaller l’application Claude pour GitHub ne sert à rien : Thierry l’a fait quatre fois.
- **À faire en début de session** : rattacher le dépôt avec l’accès en écriture ; si la réponse indique `push_check: refused` alors que `list_repos` donne `can_push: true`, **le dire tout de suite à Thierry et proposer d’ouvrir une nouvelle conversation**, avant tout travail. Ne pas lui redemander d’installer l’application.
- **Ne pas contourner** le refus (pas d’écriture par l’API GitHub à la place de `git push`).
- **Toujours livrer un lot `git am`** (fichier `.mbox` produit par `git format-patch --stdout <base>..HEAD`) quand la poussée échoue, avec les trois commandes pour Thierry : `git checkout main && git pull`, `git am lot.mbox`, `git push`.
- Vérifications faites le 6 décembre sur `main` à `8623815` : lot appliqué sans conflit, `verifier-trains.py` à 0 erreur (4 avertissements anciens « récit très court »), `diagnostic-memo.py` sans ligne `VIDE`.

## 2. Rôle de Claude dans le projet
- **Poste B** : structure, code, contrôle des lots de GPT et de Codex (poste A, saisie et sources), mise en ligne.
- Coordination uniquement par les journaux du dépôt : `docs/journal-transmission-ia.md` (règles générales, à lire d’abord), `docs/chantier-enfants-paris.md`, `docs/coordination-trains.md`, `docs/coordination-rafles.md`, `docs/coordination-justes.md`, `docs/coordination-memo.md`. Annoncer un lot dans le journal avant de le commencer ; consigner chaque fin de lot (format du § 6 du journal de transmission).
- Règles de Thierry : réponses en français ; Wikipédia n’est pas une source finale (sites dédiés : Mémorial de la Shoah, Yad Vashem, FMD/Livre-Mémorial, Arolsen, AMEJD, Klarsfeld…) ; aucune adresse de domicile publiée ; aucun nom lié à une IA dans les documents destinés aux collègues ; vocabulaire « camp de concentration » / « centre de mise à mort ».
- Site : https://cdsg-jean-giono-orange.github.io/N-oublions-pas/ — Mémo (Streamlit + Albert) : https://n-oublions-pas.streamlit.app/ (se redéploie à chaque poussée ; vérifier qu’il reste relié au dépôt CDSG après le transfert).

## 3. Ce que contient le lot du 6 décembre
1. **Mémo connaît l’onglet Enfants** : `notices_enfants()` dans `assistant_justes.py` lit `docs/enfants-corpus-pilote.json`, `docs/enfants-avignon.json` et `docs/enfants-biographies.json` (166 lieux, 1 583 enfants de Paris, plus Avignon) ; liens `enfants.html#enfant-…` et `#lieu-…`, convoi avec date et destination, variantes de prénom et alias. **Règle : tout nouveau fichier de lot chargé par `enfants-carte.js` doit être ajouté à la liste de `notices_enfants()`.**
2. **Trains** : effectifs des trois départs I.89 (Paris → Mauthausen, 25 mars, 27 mars, 1er avril 1943 : 55, 55, 56 hommes ; 35, 28, 32 rentrés). Le vérificateur repasse à 0 erreur.
3. **Contrôle du corpus enfants** : aucun doublon, âges cohérents, aucune adresse de domicile. À corriger par le poste A : 7 fiches sans source ; 4 enfants du 18ᵉ notés « convoi 80 » sans liste 80A–80D.
4. **Paris 16ᵉ** : relevé pour contrôle `docs/enfants-releve-paris-16.json` (reproductible : `python3 docs/recherches/paris-16/construire.py`) — 118 correspondances certaines, 10 probables, 14 non retrouvées ; 79 enfants reliés à 9 lieux (plaques et stèle). Détail et cas particuliers dans `docs/chantier-enfants-paris.md`. **Le corpus commun n’a pas été modifié.**

## 4. Prochaines actions proposées
- **16ᵉ intégré le 6 décembre** (voir fin de lot dans `docs/chantier-enfants-paris.md`). Ancienne consigne : intégrer le 16ᵉ dans le corpus si Thierry ou GPT le valident (ou laisser GPT le faire, selon le journal) : un lieu par plaque, une fiche par enfant certain ou probable relié à un lieu, `lieux_associes` pour les six enfants déjà présents (Exlère, Lobel Francine, Muller Richard, Szprajregen, Zerbib, Zussmann) ; ne pas fusionner les deux Madeleine Frydman ; Klaus Rotter n’a pas été déporté.
- **Rejouer Mémo en ligne** après la poussée : « Gilbert Cherkasky », « Sami Adelsheimer », « stèle du square Léon-Serpollet », « enfants du 18e », « Ravensbrück », « Qu’est-ce qu’un Juste parmi les Nations ? ».
- **Suite du chantier enfants** selon le relais de GPT dans `docs/chantier-enfants-paris.md` : Paris 20ᵉ (listes par école et stèle, Comité Tlemcen), puis Avignon (liste AMEJD Vaucluse, Gilbert Cherkasky en modèle de fiche familiale). Lire le journal avant : GPT a peut-être déjà pris ces lots.
- **Contrôle des derniers lots de GPT** (enfants, familles Cherkasky–Marcou) avec le même script de contrôle que le 6 décembre : doublons, convois existants, âges, sources, absence d’adresses.

## 5. Méthode qui a fonctionné pour les rapprochements d’enfants
- Relevé AMEJD de l’arrondissement → transcription (nom, prénom, âge, naissance, commune seulement).
- Mémorial des enfants de Klarsfeld : pages `C10.shtml` à `C86.shtml` sur phdn.org, lues dans Claude in Chrome (lecture des `<tr>` les plus internes, en-tête « CONVOY n » ; C80 = Bergen-Belsen, C86 = enfants morts en France). Correspondance certaine = nom + date de naissance ; puis recherche par date seule pour les variantes de graphie.
- Page « établissements scolaires » de l’AMEJD pour le lien au lieu (E élève, AE ancien élève, Qr habitait le quartier, * rentré).

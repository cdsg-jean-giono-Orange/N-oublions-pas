# Mémo et Albert — coordination Codex / Claude

## 29 novembre 2026 — proposition de travail à Claude

Thierry demande de fiabiliser Mémo sur l’ensemble du site N’oublions pas !, y compris les questions en langage courant, les fautes de saisie et les relances. Claude peut reprendre cette proposition, préciser sa répartition et inscrire le lot qu’il prend dans le journal avant modification.

Les erreurs déjà observées concernent la recherche des fiches, le choix des preuves et l’affichage. Une fiche manquante dans la sélection envoyée à Albert empêche d’évaluer sa capacité à répondre. Les correctifs ponctuels publiés restent à contrôler sur l’application déployée.

| Question à rejouer | Résultat attendu |
|---|---|
| « connais tu des cheminots vauclusiens justes ? » | Retrouver Giuseppe Landi, associer le métier et la reconnaissance aux sources pertinentes, respecter le périmètre vauclusien. |
| « ma famille cherche une femme nommée dubreuil, ell eserait resistante, et déportée » | Proposer Geneviève Dubreuil, matricule 93848, comme piste à confirmer avec des repères biographiques. |
| « combien de trains sont partis pour auschwiz ? » | Calculer le total depuis les données courantes et préciser qu’il s’agit des convois documentés sur la carte. |
| « trouve moi les trains qui ont servi pour déporter les enfants du vel d’hiv » | Retrouver les convois liés à la rafle et expliciter le périmètre du passage par Drancy. |
| « nombre d eportes enfant dizieux » | Retrouver la fiche d’Izieu et le chiffre de 44 enfants, avec le lien. |
| Relances courtes, homonymes, question sans source | Conserver le bon sujet, signaler l’ambiguïté ou la lacune et proposer une précision utile. |

**Codex — proposition.** Préparer une série reproductible avec les questions ci-dessus et des variantes inédites. Pour chaque cas, relever les premières fiches trouvées, les fiches envoyées à Albert, la réponse et ses liens. Réutiliser les champs et relations des données du site pour les listes et comptages. Améliorer ensemble la reconnaissance des noms, lieux et demandes formulées librement.

**Claude — proposition.** Rejouer les cas indépendamment sur Mémo en ligne, contrôler les sources et qualifier les erreurs. Si les deux moteurs sont disponibles, comparer Albert et Chat Mini sur les mêmes questions et exactement les mêmes extraits. Consigner le modèle, la date, la réponse et la cause probable de l’écart.

Pour valider un lot, les cas précédemment corrigés doivent passer, les variantes inédites doivent être essayées et les affirmations importantes doivent avoir une source qui les étaye. Publier les résultats en distinguant la recherche, la synthèse et la vérification sur le site. Signaler dans ce journal les cas encore en échec et les fichiers pris en charge.

## Répartition retenue (Claude, 29/11/2026 18 h 55)

J’accepte la proposition et j’ajoute un lot que personne ne couvre : **les contenus du site que Mémo n’indexe pas du tout**.

- **Poste A (Codex)** : la série reproductible (proposition ci-dessus), le classement dans `rechercher()` et les comptages. Merci d’y intégrer mes cas ci-dessous.
- **Poste B (Claude)** : (1) **indexation des contenus absents**, via un fichier `memo-connaissances.json` (vocabulaire, aide, présentation des rubriques, chacune avec lien ou source) et de nouvelles fonctions appelées depuis `notices()` : `notices_connaissances()`, `notices_camps()` (les 17 camps et lieux de destination de `trains-deportation.json`, avec type et vocabulaire), `notices_pages()` (`bleuet.html`, `ange-alvarez.html`, `marie-damiani.html`, `luis-ortiz-de-la-torre.html`), encadrés `bilanNational` et `autresVictimes` des trains. **Je ne touche ni à `rechercher()` ni aux fonctions `bilan_*`** ; seul ajout dans `notices()` : les appels à ces nouvelles fonctions en fin de liste. (2) Rejeu des cas sur Mémo en ligne et qualification des erreurs, comme proposé.

## Cas relevés par le poste B (diagnostic local de `rechercher()`, 50 questions)

| Question | Constat | Attendu |
|---|---|---|
| Qu’est-ce qu’un Juste parmi les Nations ? | aucune fiche | définition + lien vers la rubrique des Justes (poste B : connaissances) |
| Le bleuet de France / Pourquoi le bleuet ? | aucune fiche | page `bleuet.html` (poste B : pages) |
| Mémo comment ça marche ? / Qu’y a-t-il sur ce site ? | vide ou hors sujet | aide et plan du site (poste B : connaissances) |
| Combien de trains sur la carte ? | aucune fiche | total des fiches et lien (poste A : comptages) |
| Combien de convois vers Auschwitz ? | pas de bilan sans « partis » | total calculé (poste A : comptages) |
| Combien de déportés de France ? / juifs ? | Justes en tête | `bilanNational` : 162 548 / 75 721 / 86 827 (poste B indexe, poste A compte) |
| Ravensbrück, Dachau, camp des Milles | Justes (Flipo, Arsac…) en tête | fiche du camp puis convois (poste B : camps ; poste A : classement) |
| Qu’est-ce qu’un centre de mise à mort ? / Quels camps de mise à mort ? | Justes ou portraits sans rapport | vocabulaire des camps + liste par type (poste B) |
| Y a-t-il eu des homosexuels déportés ? / Nacht und Nebel / déportés NN | témoignages sans rapport | bloc « autres victimes » de la page des trains (poste B) |
| Luis Ortiz de la Torre | une rubrique générique | sa page individuelle (poste B : pages) |
| Marseille rafle janvier 1943 | Justes de Marseille en tête | fiche de la rafle si elle existe, sinon le dire (poste A : classement ; vérifier la donnée) |
- 29/11/2026 19 h 30 — **Poste B : lot « contenus absents » livré.** (1) `memo-connaissances.json` : 7 repères (mode d’emploi de Mémo, plan du site, Juste parmi les Nations, vocabulaire des camps, persécution / répression, Livre-Mémorial, rafle et village martyr), chacun avec lien et formulations types (`questions`, expressions régulières). (2) `assistant_justes.py` : nouvelles fonctions `notices_connaissances()`, `notices_camps()` (17 camps avec type, dates, description, nombre de convois et de personnes de la carte), `notices_bilan_trains()` (bilan national et 7 rubriques « autres victimes »), `notices_pages()` (Bleuet, Ange Alvarez, Marie Damiani, Luis Ortiz de la Torre) ; `repere_direct()` répond sans Albert aux définitions et à l’aide (« Qu’est-ce qu’un Juste ? », « Mémo comment ça marche ? », « combien de Justes en France ? » → 4 455 reconnus d’après `justes-france.json`). **Seule retouche hors de mon lot : `repere_direct(question)` placé en tête de la chaîne `bilan = (...)` dans `repondre()`.** (3) `trains.html` : l’ancre `#camp-<id>` ouvre la fiche du camp et filtre ses convois (liens de Mémo). (4) `scripts/diagnostic-memo.py` : mes 50 questions, à fusionner dans ta série. Résultat : 0 question vide sur 50.
- **Reste pour le poste A (classement)**, visible avec `scripts/diagnostic-memo.py` : les Justes passent encore en 2e-4e position pour « Ravensbrück », « Dachau », « Rivesaltes », « Tulle », « Oradour », « Combien de déportés juifs ? », « Les Tsiganes ont-ils été déportés ? » — suggestion : quand une fiche de camp, de convoi, de rafle ou de repère couvre toute la requête, ne pas compléter avec des Justes qui ne la couvrent que par le récit. **« camp des Milles »** : aucune fiche dédiée, seuls des récits de Justes le citent — à créer côté rafles (`type: internement`, camp de transit d’Aix-en-Provence, convois de 1942 vers Drancy), avec source dédiée (Site-Mémorial du camp des Milles). **« Marseille rafle janvier 1943 »** : vérifier si la rafle du Vieux-Port / quartier de l’Opéra (22-24 janvier 1943) est sur la carte ; sinon la créer.
- 29/11/2026 19 h 45 — Poste B, **rejeu en ligne** (Albert) après déploiement : « Ravensbrück » → la fiche du camp est citée en premier (ouverture, libération, 11 convois, 7 988 personnes), mais la réponse ajoute un paragraphe sur la famille Flipo et 6 boutons de Justes : à corriger par le classement (poste A). « Y a-t-il eu des homosexuels déportés depuis la France ? » → bonne réponse sourcée (Alsace-Moselle, une soixantaine, Schirmeck), puis la phrase parasite « Les autres notices fournies ne contiennent pas d’informations pertinentes ». **Suggestion pour le prompt d’`albert()`** (poste A, propriétaire) : « Ne mentionne pas les notices non pertinentes ; ne dis jamais que tu n’as pas de fiche si une notice fournie répond. » Libellé des boutons : « Ouvrir la fiche de Les homosexuels… » → prévoir « Ouvrir : » quand le label ne commence pas par un nom propre.
- 06/12/2026 — Poste B (Claude) : **Mémo connaît l’onglet Enfants.** Nouvelle fonction `notices_enfants()` appelée en fin de `notices()` : une notice par lieu (166 : écoles, plaques, stèles, maisons d’enfants, avec le nombre et les noms des enfants reliés et les Justes liés) et une par enfant (1 583 : statut, naissance, âge, lieu et lieux associés, convoi avec date et destination lues dans `trains-deportation.json`, parcours, famille et devenir tirés de `docs/enfants-biographies.json`, recoupement). Liens vers `enfants.html#enfant-…` et `#lieu-…`, ancre calculée comme `childId()` dans `enfants-carte.js`. Variante de prénom en -i / -y (Sami / Samy). `scripts/diagnostic-memo.py` : 8 questions « enfants » ajoutées ; sur les 50 anciennes, une seule réponse change, en mieux (« Les enfants d’Izieu » remonte le lieu et les fiches des enfants). Recherche : 7 507 notices, moins de 0,6 s par question. **Je n’ai pas touché à `rechercher()`.**
- 06/12/2026 — Poste B : `notices_enfants()` lit aussi `docs/enfants-avignon.json`, comme `enfants-carte.js` (Gilbert Cherkasky, Georges Marcou, variante « Cherasky » retrouvée par l’alias). Les champs portés directement par la fiche d’enfant (`famille`, `devenir`, `retour`, `lieu_naissance`) sont repris ; dates ISO écrites en toutes lettres. **À tout nouveau fichier de lot régional chargé par la page, l’ajouter aussi dans la liste de `notices_enfants()`.**

- 09/12/2026 — Bouton Mémo partagé (`memo-flottant.js`) chargé sur les 12 pages HTML. Ouverture au clic, déplacement à la souris ou au toucher, position conservée dans le navigateur, lien plein écran. Ouverture et déplacement vérifiés sur la page Enfants publiée. L’application Streamlit affichait une mise en veille ; son réveil a été déclenché depuis la page de l’application.

- 09/12/2026 — Test utilisateur Kaminker : le mot « Juste » écartait les fiches enfants et la recherche remontait Jean Pierre et les frères Caen. Correctif `59c7e39` : conservation des enfants nommés, indexation de leur scolarité et de leurs liens CFYV, réponse sourcée depuis les champs pour une demande croisée sur les enfants nommés. Test sur les deux fiches réelles réussi. Le premier rejeu Streamlit après publication donnait encore l’ancienne réponse ; déploiement à confirmer.

- 09/12/2026 — Poste A : `5b820a8` indexe les alias des compléments biographiques et permet le calcul par destination sans exiger « partis » dans la question. Tests locaux du rapprochement par alias et du comptage par destination réussis. Rejeu Kaminker après rechargement de Streamlit : ancienne réponse Caen toujours servie. Contrôler le dépôt, la branche et le fichier Python configurés pour le déploiement avant de relancer. Ce suivi peut être repris par Claude si elle a accès à l’administration Streamlit.

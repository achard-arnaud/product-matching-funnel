# Audit de convergence — 16 décembre 2026

> État historique antérieur au sprint #110. Voir [les résultats actualisés](RECETTE_sprint.md) et [la synchronisation](SYNC_skills.md). Les 28 compétences disposent désormais de scénarios de déclenchement et d’une référence de décision.

## Décision

Conserver la recherche aveugle et le routeur. Ajouter une file de réception distincte, sans transformer toute réaction en prospect. Six rôles logiques en essai, aucune nécessité démontrée de six processus permanents. Priorité au contrôle serveur et au rejet explicable avant tout travail de présentation.

Périmètre initial dev 68c5b9d4643d0b330a9733ff800c0066915a510e, inventaire après #94 37c37bbe945691492a4861090630b261c9ac3894. Sources contrôlées : arbre Git récursif non tronqué, contrats de routage, métadonnées agents, fichiers de tests, AGENTS.md, scripts de validation, app/workflows.py, app/product_workflow.py, app/target_plan_workflow.py, app/uc_graph.py, ADR-008/010/011 et documentation post-Epic. Les textes anciens décrivent encore des menus hérités. Le routeur front observé expose neuf espaces. L'affirmation « un agent charge tout » reste à démontrer : le routeur prescrit déjà une seule compétence, ou une séquence courte. La présence d'un dossier ne prouve pas son injection. Aucune télémétrie de session privée n'a été exploitée.

## Avant et après

| Domaine initial | Entrées existantes | Responsabilité cible |
|---|---|---|
| Réseau | fichier, compte, priorité, file | G1 traite le signal et peut clore sans G2. G2 résout le compte. |
| Entreprise | étude, actualité, organisation, usage | G3 reçoit un dossier sans pitch. Les recherches corporate, RH, gouvernance et presse sont conditionnelles. |
| Produit | vérité produit, ICP et matching | Référentiel indépendant. G4 seul reçoit les deux versions. |
| Commercial | personne, reach, pilote | G5 sélectionne un rôle après fit, G6 engage sous contrôle humain. |
| Learning | cas et rollups | Apprentissage transversal sans promotion automatique. |

23 puis 28 fichiers SKILL.md de premier niveau, 28 métadonnées agent. 77 862 puis 85 056 octets de corps complets avec en-têtes. Charger toutes les skills coûte donc davantage. Les cinq nouvelles totalisent 6 847 octets. Un seul corps LinkedIn pèse 1 294 à 1 443 octets, hors routeur et références. Ces mesures ne sont ni des tokens ni une économie constatée. 15 fichiers d'évaluation initiaux, 20 après ce lot. Les 100 exemples LinkedIn constituent des attendus, pas un taux de réussite du modèle.

## Revue unitaire

[Registre versionné](skill_inventory.json). Chaque occurrence possède un chemin, un blob Git, une charge, une frontière et un contrôle proposé. Revue statique selon les critères de conception et de portabilité, sans exécution des cas métier privés. Les colonnes positives et négatives sont les formulations à intégrer ou conserver dans les déclencheurs. L'absence de fichier trigger_eval dédié ne signifie pas absence de tests. Les quantités de liens ne mesurent pas la qualité.

| Propriétaire | Rôle | Déclencheur | Cas voisin à exclure | Correction ou expérience |
|---|---|---|---|---|
| ai-hiring-workspace-intelligence | G3 | Recrutements par période | Annonce recyclée → dédupliquer | Distinguer poste ouvert, pourvu et capacité déployée. Exiger date et famille métier. |
| ai-newsflow-sourcing-intelligence | G3 | Chronologie des annonces | Communiqué partenaire → preuve insuffisante | Regrouper les reprises par source primaire. Séparer annonce et livraison. |
| ai-strategy-control-tower | G3 | Mandat de diagnostic stratégique | Demande de fit → G4 | Limiter au plan et à la synthèse. Éviter la double orchestration avec le routeur. |
| application-nice | Hors | Évaluer une candidature | Prospection → G2 | Isoler le profil et les pièces privées. Retirer de la sélection commerciale. |
| business-intelligence-nice | Hors | Note de décision multisource | Fil reçu → triage | Réutiliser la hiérarchie des preuves sans charger la persona dans la recherche. |
| corporate-ai-strategy-intelligence | G3 | Priorités du rapport annuel | Nomination → cartographie des rôles | Distinguer intention, budget publié et preuve de mise en œuvre. |
| engagement-pilot-design | G6 | Cadrer un pilote admissible | Fit incertain → G4 | Exiger baseline, plafond de coût, sponsor et critère d'arrêt. |
| enterprise-demand-intelligence | G3 | Reconstituer la demande | Décrire une offre → référentiel | Tester deux catalogues différents avec une même demande aveugle et des sorties identiques. |
| enterprise-icb-mapping | G2 | Coder un secteur | Conglomérat ambigu → revue | Geler version ICB, entité et segment. Refuser un choix forcé. |
| enterprise-use-case-intelligence | G3 | Recenser un usage attesté | Suggestion commerciale → nudging | Clé stable de cas et date de retrait. Relier la preuve au périmètre exact. |
| enterprise-value-chain-causal-analysis | G3 | Analyser une cause de reprise | Inventaire simple → cas d’usage | Séparer causalité et association. Tester une cause alternative sur la même chaîne. |
| iterative-reach-matchmaking | G5 | Trouver une seconde voie autorisée | Refus explicite → arrêt | Bloquer le contournement par un autre interlocuteur. Distinguer indisponibilité et refus. |
| linkedin-dialogue | G1/G6 | Répondre au dernier tour | Premier commentaire → reply | Distinguer silence et nouvel élément. Scinder la relance si la permission diverge. |
| linkedin-reply | G1 | Contribuer à un post fourni | Réponse privée reçue → dialogue | Conserver comme voisin éditorial hors acquisition. Vérifier la réversibilité du ton. |
| linkedin-resource | G1/G6 | Guide demandé | Offre sans fit → G4 | Séparer accès documentaire et promesse produit. Tester droit inconnu et draft. |
| linkedin-review | G1/G6 | Arbitrer deux variantes | Un texte unique → dialogue | Comparer à l’aveugle et accepter le rejet des deux. Aucune conversion supposée. |
| linkedin-triage | G1 | Classer les fils entrants | Rédiger un commentaire → reply | Ajouter anti-doublon et jeu de refus multilingue. Distinguer réponse utile et qualification commerciale. |
| network-account-screening | G2 | Prioriser les comptes | Choisir une offre → G4 | Rendre le classement insensible à la marque produit et expliciter les ex aequo. |
| network-contact-intake | G2 | Importer un fichier autorisé | Texte d’un post → G1 | Réduire à l’identité minimale. Tester deux homonymes et la révocation. |
| network-study-orchestration | G2 | Rafraîchir une file | Produire l'étude → G3 | Séparer calcul de fraîcheur et réservation de tâche. Tester concurrence. |
| nice-output-engine | Hors | Mettre en forme une décision | Combler un manque de preuve → G3 | Vérifier conservation des inconnues au rendu et sortie sans interface. |
| opportunity-fit-matching | G4 | Comparer besoin figé et version | Demande non vérifiée → G3 | Priorité maximale. Tester critère éliminatoire avec score maximal et alternative sans offre. |
| person-opportunity-targeting | G5 | Classer les rôles après fit | Carte publique → G3 | Séparer autorité démontrée et titre. Révoquer les cibles après révision du fit. |
| product-icp-intelligence | Produit | Versionner un ICP | Prouver une demande → G3 | Isoler ingestion et promotion humaine. Lier empreinte et droits du propriétaire. |
| qualification-tunnel-router | Routeur | Choisir le prochain propriétaire | Diagnostic concret → déléguer | Extraire la table de transitions en projection testable. Un seul paquet chargé par défaut. |
| sector-intelligence-consolidation | Apprentissage | Consolider des études valides | Besoin nommé → G3 | Écarter études expirées et petits groupes identifiants. Tester retrait d’une source. |
| tech-leadership-org-intelligence | G3 | Cartographier la gouvernance publique | Ciblage commercial → G5 | Exiger une date de validité par rôle et distinguer mandat actuel et historique. |
| use-case-nudging | Apprentissage | Explorer les dépendances d’un cas | Matching direct → G4 | Maintenir exclusion ICB et catalogue. Tester une suggestion réfutée sans enrichissement automatique. |

## Sens des échanges

Quatre homonymes autonomes repérés dans les deux environnements : application-nice, business-intelligence-nice, nice-output-engine et tech-leadership-org-intelligence. Comparer les empreintes des dépendances avant remplacement. Les 19 autres noms initiaux ne sont pas apparus tels quels. L'absence d'homonyme ne prouve pas une capacité manquante. Pour les candidats, extraire SKILL.md, exemples synthétiques, références nécessaires et contrat des outils. Résoudre les chemins relatifs dans un bac vide, remplacer l'accès au workspace par un adaptateur explicite. Tester les deux cas de la ligne puis révoquer le paquet si la frontière se perd. Le dépôt demeure propriétaire des règles métier. Ne jamais synchroniser les profils, les entrées privées ou les environnements de rendu par copie récursive.

Les 16 capacités éditoriales observées sont regroupées par résultat : qualification de fil (3) → triage, commentaire initial (3) → reply, suite ou reprise (5) → dialogue, actif ou pont d'offre (4) → resource, arbitrage (1) → review. Conserver les identifiants de profil dans un registre privé. En cas d'ambiguïté, demander le signataire avant le chargement du contexte. Aucun connecteur ajouté. Les dépendances de publication demeurent différées.

Sales B2B enrichit G5/G6 avec budget, autorité, besoin et horizon, chacun confirmé, inconnu ou contredit. Ne pas ajouter de gate budget universel. Avant-vente intervient pour une faisabilité technique après G4, marketing produit pour le référentiel. Qualification de parcours et transfert CRM restent des adaptateurs de projection. Le standard de décision comportementale s'applique à la clarté, à la permission et à la comparaison, sans variable de persuasion dans le score.

## Risques et vérification

| Risque | Impact / plausibilité / détection | Mitigation et preuve de sortie | Résiduel |
|---|---|---|---|
| Contamination de G3 | fort / plausible / difficile | #95 comparer deux catalogues sur étude identique, filtrer côté serveur | Texte libre à contrôler |
| Compaction, mauvais appel | fort / plausible / difficile | #97 et #98 redémarrer à froid aux six frontières avec hash | Dépendances implicites |
| Double action et conflit | fort / plausible / moyenne | #98 journal privé, concurrence et rejeu idempotent | Fournisseur externe |
| Signal pris pour un besoin | fort / plausible / moyenne | #99 mesurer refus, merci et questions mal routées | Langage ambigu |
| Version périmée | fort / plausible / moyenne | #96 retirer une preuve et réviser une seule offre | Origine dupliquée |
| Mélange d'identités | fort / plausible / difficile | #95 tester substitution d'espace et permission retirée | Erreur humaine |
| Dérive documentaire | moyen / observé / facile | #100 comparer sources et rendu avant tout portage | Thème non vérifié |

Les six tests de référence couvrent reprise JSON, verdicts négatifs, projection interdite, conflit et doublon, invalidation et refus. Ce sont des tests de transitions sur verdicts fournis. Le stockage, la concurrence réelle, les métriques LLM, la reprise après compaction du modèle et la qualité des réponses nécessitent encore un essai d'intégration. Voir [ADR-012](ADR-012-funnel.md).

## Revue des 15 issues initialement ouvertes

| Issue | Traitement proposé et condition de sortie |
|---|---|
| #74 | Garder le registre amont, épingler SHA et droits. |
| #75 | Après #74, import sélectif vérifiable à blanc, exclure tout RUN. |
| #76 | Raccorder au routeur, interdire un second orchestrateur Closing. |
| #77 | Après #76, brief préparatoire avec prochaine décision et inconnues. |
| #78 | Prioriser avec #98, distinguer observation et engagement confirmé. |
| #79 | Après #78, classer objection et refus avant rédaction. |
| #80 | Prioriser avec #99, tester refus versus indisponibilité, aucun contournement. |
| #81 | Relier aux assertions de #96, refuser les slogans non étayés. |
| #82 | Garder la lecture recrutement, éviter les doublons d'annonces. |
| #83 | Garder une voie corporate indépendante, date de fait distincte de publication. |
| #84 | Vérifier les mandats publics, ne pas enrichir les contacts privés. |
| #85 | Après #82–84, étiqueter explicitement toute organisation déduite. |
| #86 | Conserver en recette privée ou fixture reconstruite, aucun verbatim réel. |
| #87 | Après #85, tester que le brief ne transforme pas les hypothèses en faits. |
| #91 | Conserver la décision de réalisation, distinguer #95–99 des parcours #100–103. |

## Séquence proposée

1. Refinement produit et ingénierie : choisir une question reçue qui mérite réponse sans opportunité, un refus et une demande qualifiable. Écrire la preuve attendue avant le développement.
2. Revue architecture : #95 et #97. Démontrer le même résultat par appel direct et routeur. Comparer coût des dépendances et taille du contexte actif. Inspecter le risque d'auto-validation du producteur.
3. Planification : #96 et #98 en parallèle logique après contrat. Démonstration avec une version retirée puis reprise à froid. Revenir au chemin existant en cas de divergence.
4. Rétrospective : #99 sur cas masqués. Trancher cinq ou six, arrêter si le bénéfice ne justifie pas le coût. Aucun déploiement sans revue humaine.
5. [Préparation du futur client](PRD_marketplace.md) après arbitrage #91. Ne pas lier la décision de matching au choix des écrans.

Reprise : partir du HEAD de dev, comparer les blobs au registre, ne rouvrir que les écarts. Première tranche #95 avec un appel sans interface et un seul compte fictif. La visibilité des projets GitHub externes et la parité complète des paquets privés n'ont pas été établies.

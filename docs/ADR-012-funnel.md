# ADR-012 — Décider sans dépendre de la navigation

16 décembre 2026 · service privé et prévalidation raccordés dans #112 et #122. Voir [ADR-013](ADR-013-orchestration.md) pour les responsabilités, les consommateurs et les limites.

## Décision et arbitrage

Garder un routeur mince et six rôles éphémères. Un seul propriétaire par opération. Les cinq chantiers d'audit ne représentent pas des états métier. Le modèle initial en quatre blocs confondait deux décisions indépendantes : prendre en charge une conversation ou ouvrir un compte, puis identifier une cible ou engager une action. À cinq, fusionner G1 et G2 reste raisonnable si le coût du triage domine. À six, une question reçoit une réponse sans créer de prospect. Mesurer ce gain avec #99. Aucun agent permanent pour la capitalisation.

| Porte et rôle | Projection et contrôle obligatoire | Échec et propriétaire |
|---|---|---|
| G1 intake · réception | Identité éditoriale unique et événement traitable. LinkedIn facultatif. Pour un compte direct, requête autorisée équivalente, sans simuler un fil. | Refus → arrêt. Remerciement → clôture locale. Question → réponse seule. |
| G2 account · qualification réseau | Résolution du compte et droit d'étude. Le classement réseau sert à ordonner la file. | Homonymie → résolution humaine, jamais création forcée. |
| G3 demand · analyste | Étude sans offre, preuves datées suffisantes, contradictions instruites et validité au cutoff. | Compléter les sources, rester en veille ou revenir à G2. |
| G4 fit · comparateur | Demande figée, version publiée, tous les hard gates puis décision positive. Une simulation draft reste en dehors du circuit. | Critère absent → attente. Contradiction décisive → rejet de la paire. Révision du besoin sans indice produit. |
| G5 target · ciblage | Rôle vérifié et autorité prête selon can_activate_plan. | Revenir aux rôles et permissions, G4 si l'offre change. |
| G6 engagement · responsable | Permission du canal et revue humaine du brouillon. | Refus terminal pour cette voie. Silence ≠ accord. Un pilote n'est ni contrat signé ni ordre d'envoi. |

## Architecture et autorités

BUILD versionne schémas, méthodes, tests et jeux fictifs. RUN privé conserve messages, projections, documents, décisions et reçus par espace. L'overlay produit suit ADR-008. L'orchestrateur ne lit que les identifiants, les états et les motifs. Le moteur pur app/funnel_gates.py reçoit des verdicts typés, sans requête réseau. Il ne valide pas les preuves lui-même. Les seuls producteurs autorisés seront les adaptateurs de validation côté serveur. Les six états ne remplacent ni les manifests d'étude ni app/workflows.py. Désactivation possible par retrait du consommateur.

Bus logique local proposé : commande → validation → écriture conditionnelle sur révision → événement immuable → projections reconstruisibles. Un seul rédacteur par agrégat. Préférer le journal existant enrichi à un second store. Étudier un broker uniquement si consommateurs indépendants et contention mesurée. Ne jamais republier un effet externe au rejeu.

Contrat cible du reçu privé : workspace, run, paire, révision, event_id, correlation_id, cause_id, horodatage UTC, étape, versions méthode et politique, empreinte des entrées, références opaques, décision, code, propriétaire de reprise et coût mesuré. Aucune conversation dans les logs. Le prototype réduit ce contrat à scope, active, stopped et receipts. Son appelant doit calculer le digest canonique incluant les contrôles. Les erreurs sont retournées, leur persistance relève de #98. Refus prioritaire sur les verdicts métier, sous contrôle d'identité et concurrence. Un conflit exige relecture puis nouvelle soumission du refus. Aucune relance automatique pendant cette résolution.

## Reprise et erreurs

Sauvegarder avant délégation et après décision. Recharger uniquement le checkpoint, le manifeste des versions et le paquet du propriétaire. À version différente, invalider le premier dépendant avant toute lecture aval. Aucun résumé conversationnel comme autorité. Doublon identique → réponse précédente sans effet. Collision → isoler. Incident de lecture transitoire → deux essais maximum puis humain. Preuve manquante → zéro retry automatique. Deux retours pour même cause sans preuve nouvelle → escalade. Les délais de fraîcheur sont ceux de la politique du type de preuve, sinon revue humaine.

## Ontologie et rétroaction

Source → fragment localisé → assertion datée → soutient ou contredit → besoin d'un compte → évalué contre version d'offre → décision → rôle → action → observation. Chaque arête porte espace, auteur, validité et référence. Dédupliquer les copies par origine. Une affirmation sans source reste hypothèse. Comparer les sources indépendantes, rechercher un contre-exemple et documenter la condition de révision. Projeter le graphe depuis les artefacts comme app/uc_graph.py, sans base graphe supplémentaire. Interdire les arêtes directes contact → besoin et tendance sectorielle → preuve de compte.

Exemple : étude D2 validée, offres V1 et W3. Remplacer V1 par V2 conserve D2 et W3, rend obsolètes le fit V1 et ses actions. Une rétractation de source de D2 remonte à G3 pour les deux paires. Le prototype traite une paire, la propagation inter-paires est à construire (#96).

Sur incident ou revue humaine, extraire un écart expurgé → distinguer observation et cause → fixture reproduisant l'échec → changement BUILD → contrôles contradictoires → décision humaine → nouvelle version, sans réécriture du RUN historique. Une préférence isolée reste locale.

## Sources de conception

- Storytelling df648206ac276feab4f7541a2757b431a57d337f : docs/architecture/ADR-1001 à 1005 (routage, preuve, rendu séparé, contexte, promotion), ADR-1007 et references/s3-operations.md. docs/planning/S3-GREENYELLOW-INTEGRATION.md distingue recette privée et construction. Reprendre le test de source modifiée et la preuve unique pour deux vues. Ne pas importer les données ni prétendre avoir rejoué le cas privé.
- Candidatures-nice f799ab77bd132d93e4ebb3646d0553d2c7093ce4 : workflow/LOOPBACK.md et LOOPBACK-INTERFACE.md. Déclenchement ciblé, empreintes et absence de promotion automatique. Ne pas transposer les données de candidature.
- Limite : la carte décrit les rôles visés. Les règles documentaires seules ne garantissent pas l'isolation des appels directs. Voir #95 à #99.

## État après le sprint #110

Les passages ci-dessus documentent la décision initiale. La projection app/funnel_evidence.py et le journal app/funnel_journal.py ont depuis été livrés. Le point de raccordement app/funnel_run.py associe dossier, identité et paire dans un flux privé et peut traiter les retraits d'un graphe. Le graphe est reconstruit, les artefacts canoniques restent la source de vérité. Les contrôles d'identité, de consentement et de rôle sont des assertions de services de confiance. Ils ne doivent jamais être alimentés directement par un formulaire. Le code de reprise ne déclenche aucun envoi.

Prévoir une revue pour les publications historiques sans empreinte de reçu. Ne pas fabriquer rétroactivement une validation. Les contrôles serveur vérifient les entrées, le service de revue exige toujours le rôle métier fit_reviewer. Le rôle technique d'administration ne vaut pas décision commerciale.

[Rejouer les scénarios](RECETTE_sprint.md) · [limites et exigences](PRD_matching.md)

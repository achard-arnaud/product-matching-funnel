# PRD — Décider de l'adéquation sans dépendance au canal

16 décembre 2026. Sprint #110. Services privés et jeux synthétiques livrés. Validation d'exploitation et raccordements externes encore requis.

## Usage et résultat

Le responsable d'étude veut pouvoir expliquer un rejet et reprendre son dossier sans relire un échange complet. Le responsable produit veut savoir quelles décisions une révision affecte. L'opérateur commercial veut distinguer le droit de répondre de la permission de prospecter.

- Une question peut se terminer par une réponse documentaire. Le coût d'une non-opportunité doit se limiter au triage et à la réponse effectivement demandée.
- Une demande confirmée sans offre admissible reste un actif de recherche. Ne jamais fabriquer une opportunité pour remplir le pipeline.
- Une offre versionnée, un profil de demande et une politique figée produisent une décision indépendante des libellés, de la marque, du rang visuel et du canal.
- Une évolution du référentiel conserve les décisions historiques consultables. Seules les actions dépendantes sont suspendues.

## Contrats fonctionnels

| Commande | Préconditions et résultat | Cas de refus |
|---|---|---|
| Qualifier l'entrée | Espace, identité, événement, droit → réponse seule, étude ou clôture | Consentement incertain, routage croisé |
| Ouvrir ou reprendre l'étude | Compte résolu, version attendue → projection aveugle | Identité conflictuelle, catalogue injecté |
| Prononcer le fit | Étude validée, offre éligible, règle versionnée → motifs, inconnues, décision | Source périmée, critère éliminatoire ou brouillon |
| Préparer l'engagement | Fit valide, autorité vérifiée, permission du canal → brouillon humain | Refus ou changement du périmètre |
| Capitaliser | Observation revue, origine, date → candidat à une amélioration | Données identifiantes ou préférence isolée promue globalement |

## Expérience de décision

Sur un corpus fictif équilibré, tester cinq étapes contre six dans un ordre aléatoire. Garder mêmes versions, entrées et validateurs. Pour chaque cas relever propriétaire attendu, chemin observé, nombre de chargements, octets d'entrée, tokens mesurés si disponibles, durée et motif. Présenter les désaccords plutôt qu'une moyenne seule. Toute relance après refus, fuite de profil ou activation sans preuve disqualifie une variante. À sécurité égale, conserver six si le triage réduit les faux positifs et si le surcoût est accepté. Sinon fusionner réception et compte en conservant la clôture locale.

Exemples de recette : un merci sans besoin ne crée aucun compte. Une demande de guide n'engage pas de pilote. Un besoin sourcé comparé à une offre draft n'ouvre pas le ciblage. Une offre publiée révisée suspend uniquement ses décisions dépendantes. Une seconde tentative avec le même événement ne produit aucun effet.

## Livraison

Ordre, limites, mesures et dépendances dans [l'audit](AUDIT_funnel.md). [Contrôles](ADR-012-funnel.md) disponibles comme référence Python. La validation des permissions, la liaison aux artefacts, le verrouillage concurrent et la persistance restent sous responsabilité serveur. Aucun changement de score ou de publication par cette tranche.

## Exigences de convergence

| Exigence | Condition de réussite | Référence |
|---|---|---|
| R1. Demande indépendante | N'accepter que les faits structurés autorisés. Rejeter une valeur imbriquée. La revue de texte libre reste humaine. | #95 · test_blind_projection |
| R2. Conditions produit | Identifiants simples ou définitions avec test et gravité. Aucun doublon, aucune conversion implicite. Tous les contrôles requis doivent être vrais. | #107 · test_fit_convergence |
| R3. Décision favorable | Vérifier espace, révision, preuve actuelle et empreinte de publication. Les statuts et verdicts ne se forcent pas via PATCH. | #95 · test_fit_http_guard |
| R4. Variante | Distinguer couverture 8 dimensions, score historique, méthode qualitative et compatibilité d'une fiche enfant. Conserver l'empreinte, la référence et la raison de rejet. | #108 · test_fit_variants |
| R5. Dépendances | Retirer une origine commune invalide uniquement ses dépendances et permet une révision plus profonde. | #96 · test_funnel_evidence |
| R6. Reprise | Au rejeu, même état, aucune seconde dépense de traitement. Un conflit remonte au responsable. | #98 · test_funnel_journal |
| R7. Actions | Un seul suivi interne malgré une réponse perdue. Budget et plafond de campagne indépendants du fit. | #109 · test_funnel_handoff |
| R8. BANT et brouillon | Budget, autorité, besoin et échéance doivent conserver leurs inconnues. Sans permission ni revue, aucun brouillon commercial. | #122 · test_funnel_run |
| R9. Valeur satellite | Une place libre modifie la priorité de recherche, jamais la qualification. Tarifer l'effort supplémentaire. | #99 #119 |
| R10. Qualité | Mesurer le nombre d'erreurs bloquantes, l'utilité de la prochaine question, les abstentions et le coût complet, avant de viser le taux de réponse. | #97 #120 |

La politique learning-variants/1.0 couvre un vocabulaire contrôlé et relit les champs objectifs, public et durée. Elle ne modélise pas encore tous les prérequis des 16 formations. Une version en brouillon produit au plus un candidat à revue. Une masterclass peut être une orientation gratuite. La méthode qualitative à neuf dimensions et le calcul historique binaire à huit dimensions restent distincts. Aucune conversion automatique entre leurs notes.

Les étapes A1 à A6 de la [carte de décision](ADR-013-orchestration.md) sont des frontières fonctionnelles. Le pilote déterministe ne tranche pas entre cinq et six en exploitation. La [recette](RECETTE_sprint.md) précise les essais et l'arbitrage. [Twenty](twenty.md) documente la frontière de réutilisation et les vérifications préalables.

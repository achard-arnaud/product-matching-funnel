# PRD — Décider de l'adéquation sans dépendance au canal

16 décembre 2026. Prototype isolé validé sur jeux synthétiques. Cible de raccordement #95–99.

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

# PRD — Du signal au patrimoine commercial

Candidat du 16 décembre 2026. Décision #91 : DEFER pour la réalisation. Les stories #100 à #103 sont préparées. Ce document ne change ni les routes existantes ni les contrôles métier.

## Objectif et frontières

Un responsable doit pouvoir répondre à trois questions : pourquoi cette offre, quelle preuve manque et quelle action reste autorisée ? Un analyste peut travailler sans voir le catalogue. Le responsable produit gère les versions sans consulter les messages. Le commercial accède aux actions après décision. Un auditeur reconstitue la décision à sa date. Aucun champ de présentation dans les critères de fit.

Conserver les espaces de app/frontend/router.js et rendre chaque rôle identifiable comme étape. Un espace peut héberger plusieurs étapes. Ne pas ajouter six menus parallèles. Home présente les tâches, les blocages et le dernier point de reprise. Insights porte la lecture transversale. Le catalogue est accessible indépendamment du parcours mais inaccessible au contexte de recherche.

| Rôle | Vue GTM et action principale | Données et résultat attendu | Recette |
|---|---|---|---|
| Réception | Discover / Entrées, trier ou répondre | File dédoublonnée, provenance, permission, fermeture locale | Merci sans piste et refus sans relance #101 |
| Compte | Discover / Comptes, résoudre | Entreprise, doublons, niveau d'accès, priorité d'étude | Une homonymie ne crée aucun compte #101 |
| Demande | Research / Besoins, instruire | Sources, niveau de preuve, contradictions, cas d'usage, date de révision | Aucun champ offre, y compris dans la réponse API #101 |
| Matching | Fit / Comparer, expliquer | Version, critères bloquants, alternative sans offre, sensibilité du résultat | Une note forte ne masque jamais un refus #102 |
| Ciblage | Targets / Rôles, qualifier | Comité, responsabilités attestées, chemin d'accès et inconnues | Un titre seul ne débloque rien #103 |
| Engagement | Reach, Engagement, Pipeline / Revoir | Brouillon, objection, pilote, échéance, décision humaine, statut contractuel | Aucun envoi implicite. Pilote distinct de signature #103 |

## Cinq parcours transversaux

1. **Offre.** Filtrer par famille, public et version. Lire prérequis, exclusions et preuves. Comparer draft et publiée. Prévisualiser une formation ou une masterclass de découverte sans confondre les formats. La publication relève de la procédure produit.
2. **Demande.** Entrer par un compte autorisé sans réseau ou reprendre une étude en attente. Annoter une contradiction, solliciter une preuve, conserver la demande si le catalogue évolue. Un échec indique la donnée attendue et son propriétaire.
3. **Matching.** Geler le besoin et sélectionner deux offres. Afficher aussi « aucune offre recevable ». Le mode contrefactuel explique quel critère ferait évoluer la décision sans changer la vérité de l'étude. L'ordre des cartes, la couleur, le prix affiché ou le canal ne modifient jamais le moteur.
4. **Engagement et contrat.** Distinguer proposition, accord pour un pilote, contractualisation et exécution. L'état signé exige un artefact vérifié et des droits dédiés. Rendre visibles la prochaine action et l'expiration. Un retour annule les propositions dépendantes, jamais l'historique.
5. **Patrimoine.** Retrouver actifs, décisions et observations par compte, version et autorisation. Distinguer preuve réutilisable et copie périmée. Export expurgé par défaut. Réutilisation intercomptes uniquement comme hypothèse dépersonnalisée.

Chaque vue gère chargement, vide, accès refusé, conflit, erreur récupérable et obsolescence. Les commandes se fondent sur la révision lue et une clé d'idempotence. Les lectures retournent des projections filtrées côté serveur. Un bouton masqué ne fait pas office de contrôle d'accès. Le changement de filtre ne déclenche ni requête LLM ni écriture.

## Audit de datamarketplace

Référence statique achard-arnaud/datamarketplace à b4eb333696c8a386e3a453250dc6daeb7ae99d61. Le document architecture_sprint1.md décrit une charte bleue sous src/assets/styles. L'arbre observé expose assets/styles et des tokens cyan. index.html référence /index.css, présent au SHA cité. Il importe les quatre feuilles sous assets/styles. Les anciens tokens verts sous assets/tokens.css ont déjà été transposés dans le funnel (e622f7c). L'apparence effective n'est donc pas certifiée. Avant de porter une règle, relever le style calculé dans une version rendue et vérifier les droits de réutilisation.

| Niveau | Source observée | Décision proposée |
|---|---|---|
| Typographie et compilation | index.html, Inter 300–700, configuration Tailwind CDN | Épingler les dépendances, repli système, vérifier les polices et ne pas recopier le chargement CDN |
| Fondations | assets/styles/tokens.css, primary oklch(75% 0.15 230), texte sombre, rayon 12 px, états success/warning/danger | Mapper vers action, surface, libellé et alerte. Tester les contrastes réels clair/sombre avant validation |
| Thèmes | assets/styles/themes.css et variables sombres de tokens.css | Conserver les rôles sémantiques. Ajouter texte et icône pour chaque état, focus visible |
| Composition | assets/layout-shell.css en grille, assets/styles/shell.css en flex, components/Layout.tsx avec tiroir mobile | Choisir un shell GTM unique. Tester hauteur dynamique, clavier et retour de focus. Éviter les conteneurs bloquant le défilement |
| Composants | assets/styles/components/ui-kit.css, Button.tsx, Marketplace.tsx, EvidenceTrail.tsx | Définir bouton, carte versionnée, filtre, chronologie et tableau comparatif. Préciser défaut, focus, attente et indisponibilité |
| Métier | App.tsx, ContractFunnel.tsx, Contractualization.tsx, Patrimony.tsx | Reprendre les parcours et la continuité d'état. Écarter mocks, portefeuille financier et appels fournisseur du domaine |
| Non-régression | docs/NRT_Rules.md | Adapter les quatre actifs de référence en cas synthétiques : admissible, brouillon, empreinte divergente, accès retiré. Contrôler les mêmes statuts dans chaque vue |

## Trajectoire et décision

Revoir #73 (exploration visuelle) et #90 (CRUD et bibliothèque) contre E03–E10 et ADR-010 avant de choisir un composant. Aucun merge implicite. Lot #100 inventaire et preuve visuelle, #101 tranche entrée→demande, #102 comparaison, #103 engagement et patrimoine. Scénario économique alternatif : vitrine statique en lecture seule sur trois dossiers fictifs, sans accès RUN. Pour une démonstration de compétences, la vitrine peut suffire.

GO conditionné à une démonstration complète, mesure réelle par scénario, budget approuvé et contrôle d'accès vérifié. Cibles proposées : zéro changement de décision selon le rendu, zéro fuite en G3, 100 % des blocages assortis d'un motif, aucune action dupliquée. Mesurer aussi temps pour comprendre un refus et capacité à citer la source après une reprise. Retour arrière par retrait de la projection et maintien du shell actuel.

## Troisième exploration, cadrage #121

Le [dossier historique](history.md) distingue les PR fermées sans fusion, le shell livré et les maquettes. Une migration du funnel vers React reste non établie. Ne pas reprendre les hypothèses passées comme contraintes du nouveau client. Qualifier les possibilités de Sites uniquement après décision #91.

| Vue | Autorité proposée | Que doit pouvoir faire l'utilisateur ? | Test discriminant |
|---|---|---|---|
| Portefeuille et vacations | Dot et projections CRM | Voir budget, fenêtres, exclusions et dernière source lue. Reprendre après interruption. | Plafond atteint sans double consultation. |
| Entrées et relais | Twenty, triage G1–G2 | Distinguer demande de support, prospect et relais. | Réponse utile sans nouvelle opportunité. |
| Besoins et contradictions | Funnel G3 | Examiner origine et contradiction sans exposition produit. | Identité de la projection avec deux catalogues différents. |
| Catalogue et comparaison | Funnel G4 | Comparer deux variantes et l'option sans offre. | Retirer F14 suspend sa décision, sans altérer la demande. |
| Rôle et engagement | Twenty avec contrôles G5–G6 | Voir le prochain geste possible, ses prérequis, un brouillon ou la raison de s'abstenir. | Un refus reste prioritaire et un pilote n'apparaît pas comme signé. |
| Retours et patrimoine | Lecture privée du moteur | Expliquer une décision à sa date et proposer une correction documentée. | Une transcription ne devient jamais un actif public. |

Avant tout écran, vérifier si une vue native de Twenty répond au besoin. Réserver un client dédié aux actions que la [cartographie CRM](crm.md) ne couvre pas. Aucun développement d'interface dans ce sprint.

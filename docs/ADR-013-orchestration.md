# ADR-013 — Qui décide, qui conserve et qui apprend ?

16 décembre 2026 · proposition pour les intégrations. Les contrats et tests locaux sont livrés, le raccordement des systèmes externes reste à qualifier. Complète [ADR-012](ADR-012-funnel.md) et le [PRD matching](PRD_matching.md).

## Décision de conception

Choisir une mission avant de proposer un agent. À coût et sûreté équivalents, retenir la séquence la plus courte qui permet de prendre une décision réversible. L'entrée réseau ne crée aucune obligation de poursuivre. Une vente exige une décision distincte. Un problème organisationnel peut donc sortir du funnel avec une recommandation utile et sans produit.

### Trois niveaux

| Niveau | Déclencheur et mandat | Autorité | Arrêt |
|---|---|---|---|
| Portefeuille | Dot lit le profil actif, l'objectif, la saison, la liste autorisée de secteurs et bassins, les exclusions et les quotas. Il propose la prochaine vacation. | Responsable commercial pour l'objectif. Dot arbitre l'ordre dans les limites déléguées. | Opposition, source indisponible, plafond atteint, absence de nouvelle information. |
| Workflow | Un routeur choisit une famille de parcours et son point d'entrée. Chaque transition exige le reçu précédent ou une preuve équivalente. | Le Funnel décide du point de reprise et des preuves. Twenty expose le dossier et les tâches. | Réponse locale, information à compléter, rejet, revue ou préparation d'un engagement. |
| Opération | Un agent reçoit une projection minimale, appelle une seule compétence propriétaire et rend un résultat contrôlable. | Le propriétaire du domaine valide le sens, le code contrôle structure et versions. | Une seule décision par appel. Si le propriétaire manque, exposer le blocage. |

### Six préoccupations distinctes

| Nature | Principe | Décision et limite |
|---|---|---|
| Développement | SDD/TDD et séparation BUILD/RUN | Contrats, fixtures fictives et versions dans Git. Transcriptions, comptes, décisions et reçus privés hors dépôt. Revue progressive des PR. |
| Domaine | Qualification indépendante et adéquation | G3 ne reçoit aucun catalogue. G4 croise deux versions. Un score de couverture ne peut servir de justification produit. |
| Données | Une autorité par objet | Référentiel produit versionné et overlays selon ADR-008. Twenty proposé pour compte, personne, activité, campagne et opportunité. Le moteur conserve la justification. |
| Orchestration | Bus logique et projections | Une commande, un responsable d'écriture, un résultat et ses causes. Un changement de vue ne rejoue jamais une opération payante. Aucun broker nécessaire pour le pilote. |
| Fiabilité | Idempotence, concurrence et invalidation | La clé de commande distingue un rejeu identique d'une collision. La révision protège l'état et la date métier détermine la fraîcheur. Une tâche CRM est recherchée avant création. |
| Connaissance | Ontologie, contradiction et apprentissage | L'origine commune se déduplique. Une observation terrain génère une hypothèse versionnée. La promotion d'une règle est un changement BUILD testé. |

## Registre de routage proposé

Chaque ligne est un workflow, pas une nouvelle skill. Le propriétaire lit d'abord les préconditions de sa ligne et charge uniquement les références nécessaires.

| Entrée et question | Chaîne de responsabilités | Décision et repli |
|---|---|---|
| Demande entrante : faut-il répondre ou étudier ? | G1 triage → réponse, dialogue ou ressource | Merci, refus et demande de support s'arrêtent localement. Un besoin explicité et admissible peut ouvrir G2. |
| Liste de comptes autorisés : que rechercher ? | G2 résolution → ICB → screening → file → G3 | Vérifier aussi les comptes discrets. L'absence de visibilité n'est pas une faiblesse de demande. |
| Actualité locale ou événement récurrent : que change ce fait ? | Dot → G1 datation → G2 rattachement → G3 étude indépendante | Dédupliquer la source primaire et les reprises. Reporter si l'événement change. Ne pas déduire une échéance acheteur de notre calendrier. |
| Relais territorial : qui peut diffuser un contenu utile ? | G1 lecture du contexte → G2 organisme → validation humaine du mandat de relais | Une fédération peut transmettre une information sans représenter un acheteur. Ne jamais lui attribuer le budget d'un membre. |
| Offre déjà planifiée : reste-t-il une capacité pertinente ? | Portefeuille satellite → plafond marginal → G1 vérification du public → G3 si besoin nouveau | Une session confirmée peut justifier une revue de diffusion. Aucun changement de fit ni pression artificielle. |
| Étude existante : que proposer ou écarter ? | Vérifier reçu G3 et fraîcheur → G4 comparaison des options et option sans offre → G5 | Incompatibilité ferme : arrêt. Critère inconnu : exposer le renseignement requis. Pas de ciblage anticipé. |
| Opportunité validée : qui peut décider et comment avancer ? | G5 disponibilité et rôle → G6 revue d'une question ou d'un pilote | Le relais et le décideur sont distincts. Message limité au canal et au périmètre validés. |
| Débrief de rendez-vous : quelle décision rouvrir ? | Observation autorisée → segment cité → étude ou rôle touché → retrait sélectif → revue | Un fait nouveau actualise le dossier. Une faiblesse récurrente de méthode peut produire un test candidat. |

Si plusieurs accroches convergent, appliquer d'abord les exclusions et le refus. Rattacher la nouvelle preuve au dossier existant. Prioriser ensuite la tâche avec date réellement documentée, puis celle dont la prochaine preuve est la plus discriminante pour le coût restant. Jamais de sommation aveugle des scores sociaux. L'attribution d'une source n'accorde aucun droit.

## Contrat et portabilité

- Le mandat porte profil, espace, objectif, campagne, périmètre, temps et requêtes restants, version de politique et curseur. Réserver les quotas avant appel reste à réaliser (#119). Distinguer une source inaccessible, une exploration partielle, un résultat vide et un fait infirmé.
- Le passage porte des identifiants opaques, une révision, un type de commande, une empreinte et des motifs. Le journal de reprise privé indexe un flux par espace, profil, dossier et paire. Les reçus ne contiennent ni prompts ni texte des messages. Le journal de plateforme continue de porter les opérations métier. La vérification des empreintes ne remplace pas l'authentification.
- Une requête répétée réutilise sa clé et son contenu. En cas de conflit, relire avant décision. En cas de réponse CRM perdue, rechercher la tâche par clé métier avant nouvelle écriture. Si les droits ou le budget manquent, restituer le curseur. Après deux incidents techniques identiques, suspendre pour analyse. Une absence de preuve ne justifie aucun retry payant.
- Le checkpoint est relu à froid avec la version de la méthode. Une modification de l'offre renvoie à G4, une source retirée à G3, une identité à G2. L'historique reste consultable. La révision d'une paire ne réécrit pas le portefeuille. En cas de défaillance en cours de propagation, conserver l'ancien instantané et rejouer les retraits avant toute nouvelle action.

## Ontologie minimale

| Nœud typé | Parents autorisés | Invariant |
|---|---|---|
| source, account, offer | racines versionnées | origine canonique pour la source, espace et date résolus en amont |
| fragment | source | localisateur obligatoire dans le magasin privé |
| claim, counterclaim | un ou plusieurs fragments | contradiction conservée, jamais noyée dans une moyenne |
| need | un compte et des assertions | interdire toute arête offre → besoin |
| fit | un besoin et une version d'offre | la décision peut être négative |
| role, permission, action, observation | respectivement fit, rôle, permission, action | pas d'action déduite d'un titre |

Extensions à instruire : établissement, zone, campagne, fenêtre, capacité, prescripteur et événement. Une relation site → zone ou campagne → fenêtre est un contexte de recherche. Elle ne se projette pas en preuve de besoin. Seules les pièces primaires datées peuvent soutenir ce dernier. Le retrait d’une permission rouvre G6. Le retrait du rôle rouvre G5 et invalide ses actions. Ces deux retours conservent le fit valide. Le graphe transmet la cause au journal, avec une seule table des frontières pour la reprise.

## Systèmes et trajectoire

1. Pilote local et cas synthétiques. Le [double Twenty](../app/funnel_handoff.py) vérifie la forme des messages. Dot propose les missions. Aucun ordonnanceur ni connecteur n'est activé ici.
2. En lecture autorisée, vérifier schéma, rôles, pagination et capacités de l'instance (#118). Comparer les résultats à la [carte Twenty](twenty.md). Réutiliser les objets existants avant d'ajouter un signal, un périmètre ou une vacation personnalisée.
3. En bac d'essai, un seul écrivain par tâche. Twenty porte l'action simple. Si un projet à dépendances passe dans Pragma, attendre confirmation et lien, puis archiver la tâche devenue projection. Aucun double rappel. Garder l'échéance client distincte de la date de préparation interne.
4. Si les coûts et les erreurs sont acceptés, autoriser une mission bornée. Aucun envoi sans accord. Retrait du connecteur et retour au double possibles sans migration des décisions métier.

## Effet de la méthode de décision comportementale

Le diagnostic peut révéler qu'une hésitation provient du risque perçu, du coût de réponse ou d'une prochaine étape incompréhensible. Il ne prouve ni intention ni état psychologique. Trois sorties sont possibles : clarifier un fait, proposer une action réversible ou s'abstenir. Cette grille intervient en G1, G4 par recherche d'une meilleure alternative, et G6. Elle ne modifie ni les hard gates, ni les permissions, ni le classement des personnes. Réserver la comparaison de variantes à une seule différence observable.

Exemple : « Je souhaite vérifier une synthèse avant signature ». Si la règle de délégation manque, une formation de 28 h n'est pas la prochaine action. Tester une question courte sur la dernière pièce reprise et sur le rôle du signataire. Évaluer la compréhension, la pertinence et la liberté de refuser avant le taux de réponse. La capacité à répondre « aucune offre » constitue un résultat valide.

## Boucle d'apprentissage par étape

G1 vérifie les contacts mal orientés. G2 note les faux doublons. G3 compare le besoin inféré au débrief autorisé. G4 recherche l'argument qui aurait invalidé le choix. G5 distingue le mandat déclaré du titre. G6 relève compréhension, refus et question laissée ouverte. Chaque agent rend une observation et une hypothèse concurrente. Le responsable compare à un second contexte, fabrique un cas fictif minimal et fait rejouer les tests voisins. Seule une revue de version peut changer la méthode. Aucun entraînement de modèle, conservation intégrale de transcription ou mise à jour spontanée des règles en production.

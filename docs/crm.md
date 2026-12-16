# Prospection et qualification — ce que les CRM apportent au funnel

Revue documentaire du 16 décembre 2026. Décisions proposées pour la conception. Les exemples sont fictifs. Aucun échange client, paramétrage CRM ou envoi réel n'a servi au test.

## Décision proposée

Confier à Twenty le suivi des personnes, entreprises, tâches et opportunités. Le Funnel décide si une étude, une proposition ou une action est justifiée et conserve les preuves versionnées. Dot peut lancer une vacation bornée à partir d'une liste autorisée. Une seule application doit posséder le calendrier de chaque tâche. Si Twenty programme déjà sa relance, Dot se limite à vérifier la file.

Cette séparation répond à une situation concrète. Une responsable formation demande la grille d'une masterclass. Le service peut traiter cette demande sans ouvrir une opportunité, sans lui attribuer un budget et sans prévoir une relance commerciale. Le passage à une étude d'entreprise demande un motif supplémentaire documenté.

## Matrice de choix

Les deux premières colonnes résument des fonctions documentées par les éditeurs. Les deux dernières expriment nos choix pour les reproduire, les modifier ou les écarter. La disponibilité de chaque fonction dépend de la version, des droits et, selon l'éditeur, de la licence. Une correspondance fonctionnelle ne prouve aucune intégration.

| Référence et cas d'usage | Mécanisme observable | Délégation proposée à Twenty | Responsabilité du Funnel et limite |
|---|---|---|---|
| [Salesforce — convertir une piste](https://help.salesforce.com/s/articleView?id=sales.faq_leads_what_happens_when.htm&language=en_US&type=5) | Rattachement à un compte et à un contact, opportunité facultative, conservation de la campagne | Rechercher la fiche autorisée, vérifier les doublons, conserver l'origine | G1–G2 distinguent simple conversation et dossier à ouvrir. Deux homonymes déclenchent une revue. Une demande de support ne crée aucune affaire. |
| [Salesforce — contribution des campagnes](https://help.salesforce.com/s/articleView?id=sf.campaigns_influence_customizable_understanding.htm&language=en_US&type=5) | La fenêtre et le modèle d'attribution déterminent la part associée à une campagne. Le modèle primaire peut donner tout le crédit à une seule campagne. | Historiser les interactions datées et la campagne d'origine | Comparer les lectures premier contact, dernier contact et interactions multiples. Une corrélation commerciale ne prouve ni causalité ni besoin. |
| [HubSpot — inscriptions et participation](https://knowledge.hubspot.com/integrations/use-marketing-events) | Filtrage par inscription, annulation, présence et durée. Le compteur brut peut inclure une inscription annulée. | Projeter la session et ses statuts à partir de la billetterie, si disponible | Dédupliquer par session et participant autorisé. Distinguer inscrit actif, présent et demande de suivi. Compter les places à partir du dernier état individuel valide. |
| [HubSpot — engagement et adéquation](https://knowledge.hubspot.com/scoring/understand-the-lead-scoring-tool) | Deux scores distincts et une décroissance possible pour certains événements datés | Afficher séparément l'activité récente et le verdict d'adéquation | L'activité sert au tri. Seule la demande vérifiée associée à une offre versionnée détermine G4. Un clic récent ne réactive jamais une preuve périmée. |
| [Dynamics 365 Sales — affectation](https://learn.microsoft.com/en-us/dynamics365/sales/work-assignment-intro) | Segments, séquences et règles d'affectation, notamment selon le lieu et la source | Vue filtrée par territoire, source et responsable | Une fenêtre géographique ou saisonnière déclenche une recherche, jamais la conclusion qu'un compte achètera. Arbitrer les chevauchements avant création d'une tâche. |
| [Dynamics 365 Sales — file de travail](https://learn.microsoft.com/en-us/dynamics365/sales/prioritize-sales-pipeline-through-work-list) | Activités manuelles et séquencées regroupées par échéance et rôle | Une tâche par action autorisée avec échéance et responsable | G5–G6 contrôlent le rôle, la permission et la validité du fit. Différer si une preuve manque. Exclure les envois en masse du pilote. |
| [Workday — coût commercial](https://doc.workday.com/admin-guide/en-us/financial-management/revenue/dan1370797707508.html) | Le connecteur Salesforce rattache des dépenses de vente à une opportunité | Restituer les coûts agrégés utiles au responsable de compte | Mesurer aussi les frais des pistes abandonnées et des conversations sans affaire dans le journal privé. Aucune hypothèse de connecteur natif Twenty–Workday. |
| [Workday — devis de services](https://doc.workday.com/admin-guide/en-us/financial-management/services-cpq/create-quote/steps--create-quote.html) | Plusieurs devis possibles sur une même opportunité avec des combinaisons de prestations différentes | Lier les références des variantes à une seule affaire | Comparer inter, intra et accompagnement selon public, capacité et contraintes. Une variante reste une hypothèse tant que prix, dates et moyens manquent. |
| [Workday — contrats et recouvrement](https://doc.workday.com/admin-guide/en-us/financial-management/revenue/dan1370797708919.html) | Le système financier complète le CRM pour les contrats, factures et règlements | Afficher la référence du contrat et le statut transmis par le système compétent | Confier signature, facturation et revenu au système de gestion concerné. Ni un fit positif ni un pilote accepté ne démontrent une signature. |

[Twenty présente les objets, activités et pipelines](https://twenty.com/fr/product) et [documente la configuration des vues, des champs et des workflows](https://docs.twenty.com/user-guide/introduction). Les projections de participation, dépenses et variantes sont des extensions à tester. Les documentations Workday consultées concernent surtout l'aval de la vente de services. Elles justifient un rapprochement économique, pas la création d'un deuxième CRM.

## Trois parcours qui partagent les mêmes contrôles

1. **Entrée spontanée.** Une demande de ressource reçoit une réponse limitée à son objet. Un refus ferme le canal. Une difficulté de travail explicite peut justifier une recherche sur le compte si elle est permise. Une seule étape de tri suffit pour un merci.
2. **Prospection ciblée.** Une liste d'entreprises ou de secteurs, un territoire et une période définissent le champ de recherche. Consigner budget, source et date de chaque observation. Vérifier le problème indépendamment des offres, puis distinguer relais, bénéficiaire, prescripteur et décideur. Un relais capable de diffuser une invitation peut n'avoir aucun pouvoir d'achat.
3. **Occasion satellite.** Une masterclass déjà confirmée dispose de places libres. La capacité et les contraintes de date déclenchent une recherche sur les publics pertinents. Le responsable de cette recherche transmet au chargé d'étude les références de comptes et le motif neutre de la recherche. Il conserve hors de son contexte l'offre à remplir et le taux de remplissage. G4 réunit seulement ensuite besoin documenté et offre éligible. La piste peut aboutir à une autre offre, une simple ressource ou une abstention.

Pour chaque parcours, conserver un motif, un responsable, une prochaine action ou une raison d'arrêt. Le dossier BANT décrit budget, autorité, besoin et échéance avec une source, une date et un état par dimension (confirmé, inconnu ou contredit). Une date de session ne remplit pas le champ échéance du client. Au stade commercial, préparer un brouillon seulement si la permission, les validations et les critères de publication le permettent. L'absence de brouillon est un résultat valide.

## Catalogue Tsaïa et fenêtres d'observation

Source des correspondances existantes : [OFFER-LD-01, version 2026-12-15.v0.4](https://github.com/achard-arnaud/product-matching-funnel/blob/4195aeba6ce82d9c667d7e62e6a841ee727a6dd0/product_catalog/OFFER-LD-01_learning-adoption.yaml). Cette version est en brouillon. Ses huit masterclasses gratuites sont des formats de découverte. Les dix liens ci-dessous reprennent le champ `related`. Les fenêtres et questions sont des hypothèses de recherche à valider localement.

| Occasion à vérifier | Question à documenter avant le matching | Masterclass et formations liées |
|---|---|---|
| Clôture de reporting | Qui reprend les calculs et combien de temps prend la vérification ? | M1 Vérification → F01 Choix de l'IA, F14 Analyses fiables |
| Intégration de nouvelles recrues | La personne sait-elle refaire le geste face à une réponse erronée ? | M2 Compétence → F05 Conception des parcours |
| Congés et remplacement d'un valideur | Quelle décision reste sans suppléant ? | M3 Responsabilités → F04 Management |
| Déploiement d'un nouvel outil | Quelle activité de transmission a disparu ? | M4 Identité métier → F17 Ancrage |
| Révision d'une règle interne | Une consigne existe-t-elle et chacun sait-il l'appliquer ? | M5 Usages informels → F07 Gouvernance |
| Renouvellement d'une prestation | Quelle dépendance reste sans dispositif de continuité ? | M6 Continuité → F06 Pilotage dirigeant, F11 Repli |
| Consultation fournisseurs | Les impacts sont-ils calculés sur des périmètres comparables ? | M7 Achats → F08 Valeur du portefeuille |
| Arbitrage d'investissement | Quel coût de reprise manque dans la décision ? | M8 Valeur réelle → F15 Arbitrage |

Six formations sont accessibles directement par la situation de travail sans lien explicite depuis ces huit masterclasses. Ne pas inventer de passerelle. Les distinguer lors de la découverte du besoin.

| Situation à vérifier | Candidat à comparer | Motif de report |
|---|---|---|
| Validation lente après automatisation | F03 Processus | Processus cible encore indéterminé |
| Absence de maîtrise des versions | F09 Fondations techniques | Incident d'exploitation à résoudre en premier |
| Action déléguée sans contrôle démontré | F10 Chaîne agentique | Remédiation critique préalable |
| Veille abondante sans décision | F12 Veille et décision | Aucun arbitrage identifié |
| Délégation mal cadrée au poste | F13 Travail délégué | Règle de délégation encore absente |
| Service plus rapide mais problème client non résolu | F16 Expérience produit ou service | Difficulté technique indépendante des compétences |

Appliquer les quatre contrôles du catalogue à chaque candidat. Identifier le public, la situation et l'écart de capacité. Vérifier la disponibilité du sponsor et des relais. Distinguer un besoin de formation d'une règle ou d'un équipement manquant. Traiter les remédiations critiques en priorité.

## Expériences de recette proposées

Tests à réaliser sur données fictives. Ces résultats sont attendus. Aucune mise en production ni évaluation de conversion n'est déduite de la revue documentaire.

| Cas | Variation contrôlée | Résultat attendu |
|---|---|---|
| CRM-01, inscription | 20 places, 12 inscriptions uniques dont 3 annulées. Rejouer une confirmation déjà traitée. | 9 inscriptions actives, 11 places libres, aucune relance automatique. Si la date reste inconnue, suspendre toute opération de remplissage. |
| CRM-02, conflit de parcours | Même entreprise dans une liste territoriale et dans une campagne saisonnière. Même intention et même période. | Deux origines traçables, une étude et au plus une tâche par action. Une campagne ne change pas la preuve du besoin. |
| CRM-03, qualification | Signal fort, besoin réel mais catalogue en brouillon ou intervention technique préalable. | G4 bloque la proposition. BANT conserve les inconnues. Aucun message commercial. |
| CRM-04, attribution | Répartir le crédit d'une affaire entre premier et dernier contact, puis changer de modèle. | Les indicateurs d'attribution peuvent varier. L'adéquation et les sources du dossier restent identiques. |
| CRM-05, portée d'une décision | Un interlocuteur accepte de relayer une ressource sans accepter de rendez-vous. | Tracer séparément les permissions. Interdire toute inférence d'autorité budgétaire ou de consentement à une démonstration. |
| CRM-06, coût marginal | Session garantie. Comparer un scénario sans effort complémentaire et une vacation limitée. | Compter uniquement les coûts additionnels de recherche, revue humaine et accueil. Si la fréquentation incrémentale reste inconnue, déclarer le coût par présence supplémentaire indéterminé. |

Pour une masterclass gratuite, suivre séparément le coût marginal, les présences, les demandes explicites de suite et l'apprentissage observable. Comparer à une session ou une cohorte comparable lorsque c'est possible. Ne pas assimiler le tarif d'une formation associée à un revenu acquis. Fixer avant la vacation la limite de requêtes, de temps humain et de coût. En l'absence de plafond validé, limiter l'exercice à une simulation.

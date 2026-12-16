# Recette — quatre expériences pour décider de la suite

Jeux fictifs uniquement. Le cas territorial est une adaptation de la recette Luxembourg. Les dates 2027, seuils et unités de coût servent au test. Ils n'autorisent ni publication, ni engagement commercial. Le corpus contient un catalogue brouillon. Une hypothèse commerciale validée par l'équipe ne devient pas automatiquement une offre publiée.

## A. Évaluer la demande à l'aveugle

**Entrée.** Deux équipes d'analystes vérifient des synthèses. Elles doivent retracer des assertions contradictoires. Cinq dimensions sur huit sont documentées. Le budget, la date d'achat et l'urgence restent à qualifier. Une annonce initiale du 15 mars est reprise par un second éditeur.

**Manipulation.** Fournir à l'analyste une projection de faits structurés. Changer successivement l'ordre des formations, le canal, la marque, le signal social et l'offre présentée dans l'enveloppe extérieure. Écarter toute valeur produit imbriquée. Fusionner les reprises de la même source avant de compter les preuves.

**Critère.** Même besoin et mêmes références en G3. Une seule origine pour deux références. Aucun contact créé. Contrôle exécuté sur la projection structurée et le graphe. Étape suivante : répéter avec deux lectures humaines masquées d'un texte inédit, en mesurant ce que la projection laisse encore fuiter dans le texte libre.

## B. Chercher à réfuter le fit

**Entrée.** Besoin de confrontation de sources, public analystes et capacité de 28 heures. Comparer F14 avec le socle F01. Les résultats des huit dimensions de preuve sont distincts du choix de produit.

**Manipulation.** Retirer F14 d'une copie. Rejouer sans changer les faits. Tester ensuite une règle de signature à décider en trois heures. Enfin proposer une masterclass gratuite comme orientation et simuler une cause strictement organisationnelle.

**Critère.** F14 est candidate à revue dans le premier cas. Elle disparaît avec sa version. La couverture 5/8 et le score binaire historique 0,80 ne suffisent à justifier aucune vente. Aucune formation compatible dans le cas à trois heures. M1 peut aider à vérifier un document, sans décider une délégation. Si le besoin est organisationnel, orienter hors formation. Les quatre contrôles catalogue sont obligatoires pour une décision favorable. Un seul manquant ou une valeur textuelle bloque. La politique de variantes est bornée à un vocabulaire contrôlé.

## C. Interruption et reprise sans mémoire de conversation

**Entrée.** Une annonce, sa reprise et un relais potentiel, plus un compte opposé. Une tâche interne à réexaminer. À la revue du 12 avril, le déploiement est reporté à novembre. L'hypothèse d'intervention du 6 juillet est à réévaluer.

**Manipulation.** Couper à chacune des six frontières. Restaurer les reçus privés et les identifiants sans transmettre le fil. Déclencher deux écritures concurrentes, puis un défaut après écriture CRM avant accusé de réception. Retirer la version V1, ensuite la source de l'étude commune D2.

**Critère.** Une seule tâche CRM retrouvée par clé métier. Le compte opposé reste exclu. Seule V1 revient à G4 lors du premier retrait. Les deux paires dépendant de D2 reviennent à G3 au second retrait. La paire indépendante demeure valide. Aucun message envoyé. Les tests exercent la reprise du logiciel. Une compaction réelle de modèle et un serveur Twenty réel restent à mesurer.

## D. Calculer le coût d'une non-opportunité

**Entrée.** Trois profils fictifs. Pour chacun : refus, demande de ressource, réaction faible, demande d'étude, silence, doublon. Le scénario satellite est une masterclass déjà confirmée avec quelques places disponibles.

**Manipulation.** Alterner l'ordre de passage cinq et six étapes. Sur les entrées sans projet, comparer l'appel systématique au screening à l'arrêt après triage. Imputer une unité fictive par opération. Contrôler séparément le coût marginal de la campagne et l'éligibilité de chaque personne.

**Résultat du double déterministe.** 18 cas par variante, 0 erreur et 6 abstentions par variante. Sur les 15 non-opportunités, 30 opérations contre 15. L'écart découle de la règle de simulation. Il ne chiffre ni un coût LLM, ni un taux de conversion. Verdict de qualité : égalité. Ne décider du découpage de production qu'après mesure des temps, crédits, erreurs, faux positifs, refus et reprises sur un corpus distinct.

**Décision à prendre.** Une place libre ouvre une revue si la session est maintenue et le coût supplémentaire acceptable. Elle ne modifie aucune preuve de besoin. Suivre présence, demande de suite et acquisition observable. Un calendrier éditorial ne crée pas une urgence d'achat.

## Rejouer localement

Depuis la racine avec les dépendances QA du dépôt :

```bash
python -m unittest discover -s tests -p 'test_blind_projection.py'
python -m unittest discover -s tests -p 'test_fit*.py'
python -m unittest discover -s tests -p 'test_funnel*.py'
python -m unittest discover -s tests -p 'test_skill*.py'
```

[Contrat G3](../app/demand_policy.py) · [comparaison](../app/fit_variants.py) · [reprise](../app/funnel_run.py) · [double et comparateur](../app/funnel_handoff.py)

## Évaluation des déclencheurs

Sur la version [#113](https://github.com/achard-arnaud/product-matching-funnel/pull/113), deux lecteurs indépendants ont jugé 560 paires sans accès à la clé. Pour chaque description, les 20 requêtes étaient regroupées en ordre mélangé. La tâche est binaire : cette compétence doit-elle répondre ? Premier relevé 560/560. Second relevé 559/560, un faux positif. L'unique désaccord concernait une revue stratégique de plusieurs domaines sans objectif IA explicite. La description a été resserrée et un test de frontière ajouté. Ce dernier contrôle est structurel. Les deux relevés précèdent cette correction.

Ces scores ne mesurent ni la compétition simultanée de 28 candidats ni la pertinence métier de la réponse. Le corpus est équilibré, comporte des exemples très explicites et peut induire un effet de groupe. Pour la prochaine passe, proposer une seule requête sans nom de skill, autoriser l'abstention et contrôler le propriétaire choisi parmi les 28. Réserver un ensemble de requêtes inédites, avec seconde industrie et cas en anglais.

```bash
python scripts/skill_captests.py prepare "$HOME/pmf-review-new"
python scripts/skill_captests.py score "$HOME/pmf-review-new"
```

Entre ces commandes, ne donner au lecteur que tasks.json. Le correcteur conserve key.json. Le lecteur dépose un objet answers.json qui associe chaque identifiant à un booléen. Utiliser un dossier privé neuf à chaque opération. Ne jamais déposer les entrées client dans Git.

## Seconde lecture en compétition

Après #123, deux lecteurs ont choisi parmi les 28 descriptions révisées ou une abstention pour 32 requêtes inédites portant principalement sur des établissements de santé. Chacun a retrouvé 28 propriétaires et 4 abstentions. Ni clé ni exemple corrigé dans l'entrée. Le profil de la note de décision et le minimum d'études pour une consolidation sectorielle restent à vérifier par la skill après routage. Ce petit échantillon de demandes explicites ne mesure pas la qualité de livraison, le transfert terrain ou les usages ambigus spontanés.

Un contrôle complémentaire de la chaîne graphe → journal a reproduit une erreur sur le retrait d'une permission. La table de reprise est désormais commune au moteur et au journal. Le cas test_permission_then_role_reopens_only_required_steps vérifie un retour successif à G6 puis G5, sans retrait de G4. Les brouillons restent indisponibles après le retrait.

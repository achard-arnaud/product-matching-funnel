# Synchronisation et contrats de déclenchement

## Une source par responsabilité

Le dépôt versionne les contrats du produit et les tests. Les profils GPT sont des consommateurs potentiels. Une PR fusionnée ne publie aucune mise à jour dans GPT. Aucun mécanisme bidirectionnel ne doit écraser silencieusement le meilleur des deux paquets.

| Passage | Condition et objet transmis | Preuve et repli |
|---|---|---|
| Dépôt vers GPT/Codex | Sélectionner une capacité par scénario, embarquer SKILL.md, références relatives et scripts explicitement autorisés. Déclarer dépendances et version. | Vérifier le blob et les dépendances sur espace propre, entrées positives, voisines et indisponibilité des outils. Conserver la version précédente. |
| GPT vers dépôt | Comparer entrées, sorties, exclusions, permissions et exemples. Extraire uniquement la méthode transposable. | Une fixture échoue puis réussit. Les éléments d'identité restent privés. |
| Twenty vers workflow | Découvrir les commandes et compétences effectivement exposées avec les droits du profil. Garder nom, version, rôle et mécanisme de repli. | Si la capacité manque, signaler la frontière et utiliser le double en test. Ne pas inventer d'appel réussi. |
| Workflow vers Twenty | Lier l'identifiant de tâche, la décision, les motifs et les références autorisées. | Rechercher par clé avant toute écriture répétée. Aucun prompt ni transcription dans la note CRM. |

Quatre homonymes autonomes avaient été relevés : application-nice, business-intelligence-nice, nice-output-engine et tech-leadership-org-intelligence. Un nom commun ne démontre pas une même portée. Les cinq compétences LinkedIn du dépôt restent génériques. La distribution éditoriale extérieure n'a aucune incidence sur les contrôles du moteur.

## Évolution du catalogue

[PR #94](https://github.com/achard-arnaud/product-matching-funnel/pull/94) introduit les cinq contrats génériques. [PR #111](https://github.com/achard-arnaud/product-matching-funnel/pull/111) ne change que les métadonnées et leurs tests. [PR #113](https://github.com/achard-arnaud/product-matching-funnel/pull/113) introduit les références métier et les contrôles de capacité. Le suivi du sprint est [#110](https://github.com/achard-arnaud/product-matching-funnel/issues/110).

Conserver les 28 identifiants techniques pour les invocations et les liens déjà publiés. Optimiser les titres affichés, le résultat, deux situations d'appel et le voisin à exclure. La description commune tient en quatre lignes. C'est une convention locale. Les règles de publication des paquets et leur découverte sont propres au client. Voir [Agent Skills](https://agentskills.io/specification) et [guide OpenAI](https://developers.openai.com/codex/skills/). Vérifier sur le client cible si les descriptions sont injectées au démarrage ou découvertes ensuite. Mesurer séparément nom, métadonnées, corps et références effectivement ouverts.

Les 28 descriptions décodées passent de 11 585 à 6 849 octets UTF-8 après correction de la frontière stratégie IA. Cette mesure est indépendante du coût de contexte réel. Pour préserver la continuité, un renommage de slug doit démontrer une collision, prévoir une table de transition et repasser les tests d'appel explicite.

## Renforcement et retraitement

Pour chaque entrée du [registre](skill_inventory.json), consulter le lien references/decision-case.md en cas d'incertitude. Comparer trois options : garder une compétence quand l'objet de décision reste unique, séparer si les autorisations ou les artefacts changent, composer lorsque deux savoir-faire aboutissent à deux sorties distinctes. Les titres ne justifient pas seuls une fusion.

Exemples : conserver triage et dialogue séparés, car le premier ne rédige rien. Composer comparaison et ciblage avec une validation intermédiaire. Différer une séparation de la relance et du dialogue tant qu'une différence récurrente de permission ou de qualité n'est pas mesurée. Employer les règles de persuasion éthique pour réduire la charge de réponse. Ne jamais injecter ces règles dans le calcul d'éligibilité.

Pour chaque remontée, enregistrer l'étape, l'écart, une explication concurrente et le test qui les départage. Le propriétaire tranche après revue. [Protocole et résultats](RECETTE_sprint.md).

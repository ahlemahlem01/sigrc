# Bilan technique (dossier de soutenance)

État du système au 30/11/2026, après l'intégration du jeu d'images « anomaly-detection-cable », le réentraînement des modèles
(arrêt précoce, régularisation), la montée en charge et le découpage des gros fichiers du frontend.

## Tests automatisés (relancés le 30/11/2026)

| Suite | Résultat |
|---|---|
| .NET : application (unitaires) | 152 réussis, 0 échec |
| .NET : API des plans (intégration, SQLite en mémoire) | 419 réussis, 0 échec |
| .NET : API d'authentification | 37 réussis, 0 échec |
| Jest (frontend) | 173 réussis sur 42 suites, 0 échec |
| Typage du frontend (`tsc --noEmit`) | sans erreur |
| Service ML (`pytest tests`) | 86 réussis, 0 échec |

L'intégration continue (GitHub Actions) lance ces suites ; les audits de dépendances (`npm audit`, `pip-audit`) y sont **informatifs** :
`npm audit` signale encore des alertes, presque toutes dans l'outillage de compilation (`react-scripts`), pas dans le code livré.

## Base de données

| Contrôle | Résultat |
|---|---|
| Migrations | 27 (API des plans, dernière : `SuperadminDepartmentWatch`) et 7 (API d'authentification, dernière : `AuthPlanApproval`) |
| Réclamations (répertoire, 30/11) | 4 407 : 356 en cours, 126 validées, 3 925 clôturées, 0 rejetée |
| Dont réclamations de test du modèle d'image | 48 (« dossier de test CV »), générées, importées puis enrichies (Ishikawa, Pareto, 5 Why) |
| Sauvegarde / retour arrière | `deploy/backup-db.sh` et `deploy/restore-db.sh` ; chaque correction de données garde une table de sauvegarde et un script de restauration (`ml-service/rollback_enrich_cv_test.sql`) |

Les comptages détaillés (plans, actions, orphelins) n'ont pas été relancés pour ce bilan : voir `docs/NON_REGRESSION.md` pour les contrôles avant / après chaque évolution.

## Modèles

| Modèle | Données / méthode | Mesure |
|---|---|---|
| Image (YOLOv8n) | 4 jeux Roboflow publics, 11 classes, 22 époques | mAP@50 0,71 sur 178 photos de test ; 41 / 48 bonnes propositions sur les 4 nouvelles classes (14 photos d'origine seulement) |
| Recommandation | GradientBoosting, arrêt précoce par date, régression logistique L1 / L2 | AUC ≈ 0,78 (≈ 0,76 sans l'employé) |
| Délai de résolution | régression par quantiles p50 / p80, arrêt précoce par date, L2 | gain ≈ 5 % (employé connu), ≈ 2 % (inconnu) |

## Fonctionnalités récentes

- Codes défaut `COPPER_BENT` et `CABLE_MISSING` ; correspondance des classes d'image (`cv_class_map.json`) ; le service d'image sert aussi les anciens jeux.
- Recommandation : seuls les employés sont proposés (administrateurs et super-administrateurs exclus).
- Montée en charge : tâches de fond sur une seule copie (`Scaling__RunBackgroundJobs`), relais SignalR par Redis, répartition de charge Caddy (`deploy/`).
- Pages « Listes de référence » et « Workflow des réclamations » pleine largeur.
- Frontend : `EightDPage.tsx` et `Useclaimsdirectory.ts` allégés (styles, utilitaires, hook des personnes assignables et règles de phase extraits, avec tests).
- Dépendances Python et image PyTorch figées ; guide de maintenance dans `docs/GUIDE_COMPREHENSION_ET_MAINTENANCE.md`.
- Dossier de démonstration (`docs/demonstration/`) : 4 réclamations avec toutes les étapes 8D prêtes à copier.

## Points à annoncer honnêtement

- Les données sont en grande partie un **jeu de référence généré** (bandeau affiché sur la vue d'ensemble), complété par 48 réclamations de test : les performances des modèles ne sont pas celles de l'historique réel de Coficab. Le réentraînement sur l'historique réel est l'étape suivante.
- Le modèle d'image est entraîné sur des images publiques ; les 4 nouvelles classes viennent de 14 photos d'origine, donc le 41 / 48 est optimiste. Il n'a jamais vu de photo Coficab.
- Le gain du modèle de délai est modeste (≈ 5 %) : il aide, il ne remplace pas le jugement du responsable.
- La montée en charge est testée en local (plusieurs copies, SignalR avec affinité par cookie) ; la topologie multi-copies en production et un test de charge restent à faire.
- La réclamation REC-2026-1658 a été clôturée en base mais son dossier 8D reste à l'étape D2 dans l'interface.
- `EightDPage.tsx` fait encore environ 870 lignes : les panneaux D1 à D8 ne sont pas encore séparés.

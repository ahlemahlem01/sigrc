# SIGRC : guide de compréhension et de maintenance

Ce guide s'adresse à l'équipe qui reprend SIGRC chez Coficab (qualité, informatique, développeurs). Il explique à quoi sert chaque
partie, où elle se trouve, comment l'exploiter et comment la faire évoluer. Il complète le `README.md` (démarrage), `docs/ARCHITECTURE.md`
(parcours d'une réclamation et service d'image), `docs/MODELE_DELAI_ML.md` (modèle de délai) et `deploy/SCALING.md` (montée en charge).

## 1. À quoi sert SIGRC

SIGRC suit une réclamation qualité de sa déclaration à sa clôture :

1. **Déclaration** : formulaire guidé (client, lot, quantités, photo). Un modèle d'image propose le type de défaut à partir de la photo,
   un second avis (Gemini) le confirme ou le conteste, et la personne tranche.
2. **Aide à l'assignation** : le modèle de recommandation classe les employés selon leur ponctualité passée ; le modèle de délai estime
   l'échéance.
3. **Dossier 8D** (D0 à D8) : équipe, confinement, causes (Ishikawa, Pareto, 5 Pourquoi guidés par un coach IA), plan d'action CAPA avec
   preuves, vérification, extension aux autres postes, rapport PDF client.
4. **Pilotage** : tableau de bord, alertes d'anomalie, rapports planifiés (Excel, PDF), notifications en temps réel, assistant qualité.

Principe de conception : **l'intelligence artificielle propose, la personne décide**. Rien n'est supprimé : les données sont archivées
(colonne `IsArchived`), les modifications sont tracées.

## 2. Vue d'ensemble de l'architecture

```
Navigateur ── Interface React (Vercel ou nginx) ──┬── API d'authentification (ASP.NET Core 9, OpenIddict)  :5119
                                                  ├── API réclamations / 8D / plans (ASP.NET Core 9)       :5129
                                                  ├── Service ML (FastAPI, scikit-learn)                   :8001
                                                  └── Service d'image (FastAPI, YOLOv8)                    :5000
                       Les deux API ── SQL Server (schémas app_auth et actionplan)
                       API plans ── service ML, service d'image, Gemini (appels sortants)
```

| Composant | Dossier | Rôle |
|---|---|---|
| Interface | `coficab-auth-frontend` | React 19, traductions fr / en / it (`src/i18n/locales`), pages par rôle |
| API d'authentification | `Coficab.Auth/Coficab.Auth.API` | connexion, jetons (OpenIddict), comptes, rôles, permissions, journal de connexion |
| API plans et réclamations | `Coficab.Auth/Coficab.ActionPlan.*` | réclamations, 8D, analyses, plans d'action, KPI, import, rapports |
| Service ML | `ml-service` (`api.py`) | recommandation du responsable, estimation du délai, fouille de données |
| Service d'image | `ml-service` (`app.py`, `Dockerfile.cv`) | détection du défaut sur photo, cas similaires par l'image |
| Base de données | SQL Server | schéma `app_auth` (comptes) et `actionplan` (métier) |

Organisation du code de l'API plans (architecture en couches) : `Core` (entités et règles), `Application` (cas d'usage MediatR,
validateurs, événements métier), `Infrastructure` (EF Core, migrations, requêtes), `API` (contrôleurs, services d'arrière-plan,
configuration). Les tests sont dans `*.Tests`.

## 3. Rôles et droits

| Rôle | Peut |
|---|---|
| `user` (employé) | déclarer, traiter les réclamations et plans qui lui sont assignés, consulter ses indicateurs |
| `admin` | assigner, valider (analyses D4, plans CAPA, clôtures), consulter tableaux de bord et rapports, gérer ses périmètres |
| `superadmin` | tout, y compris les paramètres globaux (workflow des réclamations, listes de référence, permissions) |

Les droits fins sont des **permissions** (catalogue et matrice dans l'administration). Elles voyagent dans le jeton d'accès : un changement de
droits atteint la personne en quelques minutes (durée du jeton : 5 minutes par défaut, `Auth:AccessTokenMinutes`).
Le modèle de recommandation ne propose que des employés (`user`) : les administrateurs ne sont pas candidats.

## 4. Données

Deux schémas dans la même base :

| Schéma | Contenu principal |
|---|---|
| `app_auth` | utilisateurs, rôles, permissions, clients OpenIddict, journal de connexion |
| `actionplan` | `Claims` (réclamations), `IshikawaAnalyses` / `IshikawaCauses`, `FiveWhyAnalyses` / `FiveWhySteps`, `EightDDossiers` / `EightDVersions`, `ActionPlans` / `PlanActions`, `ReferenceItems` (listes de référence), `UserProfiles`, `Notifications`, `ImportBatches`… |

Règles à respecter :

- **Ne jamais supprimer** : archiver (`IsArchived = 1`) ou fusionner. Les scripts `scripts/restore-*.sql` montrent la pratique : chaque
  correction de données a son script de retour en arrière.
- **Migrations** : EF Core, appliquées automatiquement au démarrage de chaque API. Après toute modification d'un modèle, créer la migration
  (`dotnet ef migrations add <Nom>`) : la CI échoue si des changements de modèle n'ont pas de migration.
- **Types de défaut** : source unique dans `ml-service/defect_catalog.json` (voir section 8).
- **Listes de référence** (clients, lignes, équipes, types de défaut, domaines) : modifiables par un administrateur dans l'application,
  page « Listes de référence ». Une entrée désactivée n'est jamais supprimée.

## 5. Services d'arrière-plan (API plans)

Six tâches tournent dans l'API plans : migration de la base, initialisation des données de référence, activité des employés, rapports
planifiés, résumé de notifications, calcul des vecteurs de recherche sémantique. En plus, la détection d'anomalies est pilotée par des
événements métier (création ou clôture d'une réclamation), pas par une tâche périodique.
Avec **plusieurs copies** de l'API, une seule doit les exécuter : `Scaling__RunBackgroundJobs=false` sur les autres (voir `deploy/SCALING.md`).

## 6. Configuration

Tout se règle par variables d'environnement (fichier `.env` pour Docker, modèle : `.env.example`). Les plus importantes :

| Variable | Rôle |
|---|---|
| `MSSQL_SA_PASSWORD` | mot de passe de la base (obligatoire) |
| `PUBLIC_HOST`, `FRONTEND_URL` | adresse publique du serveur et de l'interface (production) |
| `Auth__Issuer` | adresse publique de l'API d'authentification, **identique sur les deux API** |
| `AUTH_SIGNING_CERT_BASE64`, `AUTH_ENCRYPTION_CERT_BASE64`, `AUTH_CERT_PASSWORD` | certificats des jetons (sans eux, chaque redémarrage déconnecte tout le monde) |
| `ML_DATASET_KEY` | clé d'accès au jeu d'entraînement des modèles (au moins 16 caractères) |
| `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_FALLBACK_MODELS` | second avis d'image, coach des 5 Pourquoi, assistant qualité, recherche sémantique |
| `SMTP_*` | courriels (mot de passe oublié, verrouillage, bienvenue) |
| `TURNSTILE_*` | captcha Cloudflare de la connexion (désactivé tant que la clé secrète est vide) |
| `SEED_SUPERADMIN_PASSWORD`, `SEED_ADMIN_PASSWORD` | comptes créés au premier démarrage (absents en production : comptes non créés) |
| `RUN_BACKGROUND_JOBS`, `REDIS_URL` | montée en charge (voir `deploy/SCALING.md`) |

Ne jamais commiter `.env`, les certificats ni les fichiers `.bak` (ils sont dans `.gitignore`).

## 7. Exploitation courante

### 7.1 Démarrer, arrêter, surveiller

```bash
docker compose up -d --build        # démarrer (ou mettre à jour)
docker compose ps                   # état des conteneurs
docker compose logs -f auth-api     # journaux (idem actionplan-api, ml-service, cv-service)
docker compose stop                 # arrêter sans rien perdre (les volumes restent)
```

Contrôles de santé : API d'authentification `/health` et `/health/ready`, API plans `/health`, service ML `/health`, service d'image `/health`.
`scripts/stack-smoke.py` vérifie toute la pile (santé, connexion, jeton accepté par la seconde API, KPI).

Point d'attention : `actionplan-api` partage le réseau de `auth-api`. Après avoir reconstruit `auth-api`, recréer `actionplan-api`
(`docker compose up -d --no-deps actionplan-api`).

### 7.2 Sauvegarde et restauration de la base

```bash
bash deploy/backup-db.sh coficab.bak          # sauvegarde complète vers un fichier
bash deploy/restore-db.sh coficab.bak         # restauration (arrêter les API avant)
```

À planifier chaque nuit sur la machine qui héberge SQL Server et à copier hors de cette machine. Tester la restauration au moins une fois
par trimestre sur une base à part. Le répertoire `sqldata` (volume Docker) n'est pas une sauvegarde.

### 7.3 Mettre à jour l'application

1. Sauvegarder la base.
2. Récupérer la version (`git pull`), relire les nouvelles variables du `.env.example`.
3. `docker compose up -d --build`. Les migrations s'appliquent seules.
4. Vérifier avec `scripts/stack-smoke.py`, puis parcourir `docs/NON_REGRESSION.md`.
5. En cas de problème : restaurer la sauvegarde et relancer la version précédente (`git checkout <étiquette>` puis `docker compose up -d --build`).

### 7.4 Journaux et traçabilité

Journaux applicatifs : sortie des conteneurs (Serilog). Journal d'audit des actions sensibles : page « Audit & logs » de l'administration.
Journal de connexion : page « Journaux de connexion ». Chaque modification de réclamation, de plan et de dossier 8D est historisée.

## 8. Intelligence artificielle : modèles, données, réentraînement

Trois modèles, trois rôles, trois règles de prudence. Aucun ne remplace une décision.

| Modèle | Où | Entrées | Sortie | Garde-fou |
|---|---|---|---|---|
| Image (YOLOv8n) | `ml-service/best.pt`, service d'image | photo | code de défaut + confiance + cas similaires | seuil de confiance (0,25) ; confirmation ou correction par la personne ; aucune proposition hors des classes connues |
| Recommandation du responsable (gradient boosting) | `ml-service/artifacts/model.pkl` | type de défaut, gravité, ponctualité passée de l'employé, charge, délai alloué | classement des employés, risque de retard | « validé » seulement si AUC ≥ 0,60 **et** si les variables de l'employé apportent au moins 0,01 d'AUC ; sinon « indicatif » |
| Délai (régression par quantiles) | `ml-service/artifacts/delay_model.joblib` | défaut, gravité, client, ligne, équipe, quantités… | délai médian (P50) et prudent (P80) | utilisé seulement s'il bat les centiles de l'historique sur les dossiers les plus récents, avec un intervalle de confiance au-dessus de zéro ; sinon l'application garde les centiles |

Les trois sont entraînés sur des données de référence et sur des jeux publics d'images : **leurs performances ne sont pas celles de
l'historique réel de Coficab**. L'état de chaque modèle est lisible sur `/health` du service ML (`validated`, métriques) et dans
`ml-service/artifacts/delay_report.json`.

### 8.1 Réentraîner (à faire après l'import de l'historique réel)

```bash
cd ml-service
# recommandation (lit le jeu d'entraînement via l'API plans)
COFICAB_DATASET_KEY=<clé ML_DATASET_KEY> COFICAB_API_URL=http://localhost:5129/api python retrain.py
# délai (à partir d'un export des dossiers clôturés : voir export_closed_claims.sql)
python train_delay.py closed_claims.csv
docker compose build ml-service && docker compose up -d --no-deps ml-service
```

Seuils minimaux : 300 dossiers clôturés pour le modèle de délai, 200 lignes pour la recommandation, 20 dossiers pour que la fouille de
données propose des règles. En dessous, l'application affiche « Indicatif » ou ne propose rien : c'est normal.
Les deux scripts choisissent eux-mêmes l'arrêt précoce (nombre d'arbres) et la régularisation sur les dossiers les plus récents (validation par
date, jamais au hasard). **Sauvegarder `ml-service/artifacts/` avant chaque réentraînement** (les anciennes versions se gardent dans un dossier daté).

### 8.2 Modèle d'image

- Données : `ml-service/download_dataset.py` télécharge les jeux Roboflow (clé `ROBOFLOW_API_KEY` dans l'environnement, jamais dans un fichier).
  Les jeux ne sont pas dans Git (licences CC BY 4.0 à citer dans la documentation).
- Fusion : `python build_training_set.py --dataset4` (11 classes). Le dernier jeu ajouté ne compte que 14 photos d'origine : les images sont regroupées par photo
  avant le découpage pour qu'une même photo ne soit pas dans l'entraînement et dans le test.
- Entraînement : `python train.py --merged --keep-current --dataset4 --epochs 22 --imgsz 512` écrit le candidat dans `runs/` **sans remplacer** `best.pt`.
  Comparer ensuite classe par classe avec l'ancien modèle ; ne remplacer que si aucune ancienne classe ne perd plus de 0,10 de mAP@50.
- Apprentissage continu : les photos corrigées par les opérateurs (page « Validation des photos ») sont validées par un ingénieur qualité avant d'entraîner le modèle
  (`auto_retrain.py`, `docs/ARCHITECTURE.md`).
- Mise en service : copier le modèle dans `ml-service/best.pt`, puis `POST /reload` sur le service d'image (le jeton est `CV_RELOAD_TOKEN`).

### 8.3 Ajouter un type de défaut

Le catalogue est écrit **une seule fois** (`ml-service/defect_catalog.json`) et répété dans cinq endroits qu'un test compare :
`ProductionReferenceData.cs` (liste de référence), `src/i18n/locales/{fr,en,it}.json` (bloc `defectTypes`), `src/utils/defectLabel.ts`,
`ml-service/reference-dataset/cable_narratives.json`, et `ml-service/cv_class_map.json` pour relier une classe d'image à ce code.
`ml-service/add_new_defect_codes.py` montre la démarche complète (relançable sans danger). Lancer ensuite `pytest ml-service/tests`.

## 9. Sécurité : ce qui est en place et ce qui reste à la charge de l'exploitant

En place : authentification OpenIddict (flux code + mot de passe), jetons signés, rôles et permissions, verrouillage de compte, journal de connexion,
captcha de connexion (option), limitation de débit sur les deux API, en-têtes de sécurité et HTTPS par Caddy, port de la base fermé hors machine,
contrôle du type réel des fichiers téléversés, archivage au lieu de suppression, journal d'audit.

À la charge de l'exploitant :

- changer **tous** les secrets avant la production (mot de passe de la base, certificats, `ML_DATASET_KEY`, clés Gemini et SMTP) et ne jamais les commiter ;
- ne livrer ni compte de test, ni mot de passe de démonstration, ni fichier `.bak` ;
- licence SQL Server adaptée à la production (l'image du dépôt utilise une édition limitée ; voir `deploy/SCALING.md`) ;
- sauvegardes hors machine et mise à jour régulière des images Docker et des dépendances (`npm audit`, mises à jour .NET) ;
- les journaux du reverse proxy contiennent le jeton dans l'adresse de la connexion temps réel : limiter leur durée de conservation.

## 10. Tests et intégration continue

```bash
cd Coficab.Auth && dotnet test                 # unitaires (Application) et intégration (API)
cd ml-service && pytest tests                  # service ML
cd coficab-auth-frontend && npm test -- --watchAll=false
```

La CI GitHub (`.github/workflows/ci.yml`) exécute : build et tests du frontend, build et tests du backend avec contrôle des migrations,
tests du service ML, pile Docker complète sur une base vide. Elle ne déploie rien. Les dépendances Python (`ml-service/requirements.txt`, `requirements-cv.txt`, `Dockerfile.cv`) sont **figées** aux versions validées ; un audit de sécurité des paquets (npm et pip) tourne à chaque push, à titre informatif (il n'échoue pas la CI : lire le journal et mettre à jour les paquets concernés, une version à la fois). Le frontend est déployé par Vercel à chaque
push sur `main` ; les API, le service ML et la base tournent avec `docker compose` sur le serveur.
Avant chaque évolution, suivre `docs/NON_REGRESSION.md`.

## 11. Dépannage

| Symptôme | Cause probable | Que faire |
|---|---|---|
| Tout le monde est déconnecté après un redémarrage | certificats de jeton absents (clés éphémères) | fournir `Auth__SigningCertificate__*` et `Auth__EncryptionCertificate__*` |
| 401 sur l'API plans alors que la connexion réussit | `Auth__Issuer` différent entre les deux API, ou adresse de l'émetteur injoignable depuis l'API plans | aligner la valeur ; en production vérifier `extra_hosts` (`deploy/docker-compose.azure.yml`) |
| « captcha_failed » à la connexion | Turnstile actif, clés incorrectes | corriger `TURNSTILE_*` ou vider `TURNSTILE_SECRET_KEY` pour le désactiver |
| Aucune proposition d'image | service d'image arrêté, modèle absent, confiance < 0,25 | `GET :5000/health` (`knowsCableDefects`), relancer, vérifier `best.pt` |
| « Indicatif » au lieu de « Modèle validé » | trop peu de dossiers, ou le modèle ne bat pas la référence | importer l'historique, réentraîner (section 8.1) |
| Second avis ou coach IA muet | clé Gemini absente, quota épuisé | `GEMINI_API_KEY` ; la liste `GEMINI_FALLBACK_MODELS` essaie d'autres modèles |
| L'API plans ne démarre pas après une reconstruction de `auth-api` | elle partage son réseau | `docker compose up -d --no-deps actionplan-api` |
| Notifications en double ou rapports envoyés plusieurs fois | plusieurs copies de l'API avec les tâches de fond actives | `RUN_BACKGROUND_JOBS=false` sur toutes sauf une |
| Un nouveau type de défaut n'apparaît pas dans les listes | liste de référence non mise à jour | l'API plans ajoute les entrées manquantes au démarrage ; sinon voir section 8.3 |

## 12. Limites connues

- Les performances des modèles d'IA sont celles de jeux de référence, pas de l'historique réel de Coficab.
- Le modèle d'image a été entraîné sur des jeux publics de photos (câbles isolés, câbles d'acier, cosses, coupes de câbles à trois conducteurs) : il n'a pas été
  validé sur des photos de l'usine. La classe « fils tordus » est la plus fragile.
- La montée en charge horizontale (plusieurs copies de l'API) est préparée mais n'a pas été testée de bout en bout derrière un répartiteur (`deploy/SCALING.md`).
- Une seule machine héberge tout dans la configuration livrée : pas de redondance.

## 13. Glossaire

| Terme | Sens |
|---|---|
| 8D | méthode de résolution de problème en huit disciplines (D0 à D8) |
| CAPA / PAC / PAP | plan d'actions correctives et préventives / plan d'actions correctives / préventives |
| Ishikawa (6M) | diagramme des causes : main-d'œuvre, machine, matière, méthode, milieu, mesure |
| Pareto | classement des causes par poids ; rétrospectif (historique) ou prospectif (gravité × fréquence × détection) |
| 5 Pourquoi | enchaînement de cinq « pourquoi » pour l'apparition et pour la détection du défaut |
| P50 / P80 | délai médian / délai tenu quatre fois sur cinq |
| AUC | qualité d'un classement (0,5 : hasard ; 1 : parfait) |
| mAP@50 | qualité d'une détection d'objets sur des images |
| IATF 16949 | norme qualité automobile à laquelle l'application sert d'appui |
| PPM | pièces défectueuses par million |

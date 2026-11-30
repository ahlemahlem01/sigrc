# Montée en charge de SIGRC

Par défaut, SIGRC tourne en **une seule copie** de chaque service sur une machine : c'est suffisant pour une usine (quelques centaines
d'utilisateurs) sur une machine bien dimensionnée. Ce document décrit comment aller plus loin sans réécrire l'application.

## 1. Verticale (le plus simple)

Augmenter les ressources de la machine, sans rien changer à la configuration :

| Composant | Ressource qui compte |
|---|---|
| SQL Server | mémoire (RAM) et disque rapide (SSD) |
| Service d'analyse d'image (`cv-service`) | CPU (ou GPU) |
| Service ML (`ml-service`) | CPU |
| API | CPU, puis mémoire |

Point de départ conseillé : 4 à 8 vCPU, 16 Go de RAM, SSD d'au moins 100 Go. À confirmer par un test de charge.
Licence : l'image SQL Server du dépôt utilise l'édition de développement, interdite en production ; il faut une licence
Standard (ou Express si la base reste sous 10 Go).

## 2. Horizontale : plusieurs copies de l'API des plans d'action

Deux réglages (désactivés par défaut, donc sans effet tant qu'on ne les touche pas) :

| Variable `.env` | Effet |
|---|---|
| `RUN_BACKGROUND_JOBS=false` | cette copie ne lance **aucune tâche de fond** (migrations, données de référence, rapports planifiés, résumés de notifications, activité des employés, index sémantique) |
| `REDIS_URL=redis:6379` | les notifications en temps réel (SignalR) passent par Redis : un utilisateur connecté à la copie 1 reçoit aussi les événements produits par la copie 2 |

Règles :

1. **Une seule copie** garde `RUN_BACKGROUND_JOBS=true` (le « worker »). Si deux copies les lancent, les rapports et les alertes
   sont envoyés en double.
2. Toutes les copies qui servent les utilisateurs (« web ») ont `RUN_BACKGROUND_JOBS=false`.
3. Dès qu'il y a plus d'une copie, `REDIS_URL` est obligatoire sur **toutes** les copies, worker compris.
4. Les documents des employés sont enregistrés dans le dossier `App_Data` : il doit être un volume **partagé** entre les copies.
5. Les jetons étant autonomes (signés, certificats fournis par `.env`), n'importe quelle copie peut répondre aux requêtes
   ordinaires (30 appels protégés sur 3 copies : 30 réponses 200, testé). **Exception : SignalR.** La négociation puis la
   connexion WebSocket doivent atteindre la **même** copie ; avec une rotation simple, la connexion reçoit 404 (constaté en test).
   Il faut donc un cookie « collé » sur le chemin `/hubs` seulement (`lb_policy cookie`, voir `Caddyfile.scale`). Avec le
   répartiteur de Coficab : activer la persistance de session (affinité par cookie) pour `/hubs/*`.
6. La limitation de débit de l'API d'authentification est comptée par copie : avec N copies, la limite réelle est N fois plus haute.

### Répartition de charge

Caddy (déjà utilisé comme reverse proxy) répartit les requêtes entre plusieurs adresses :

```
{$PUBLIC_HOST}:8443 {
	import security_headers
	reverse_proxy web1:5129 web2:5129 web3:5129 {
		lb_policy round_robin
		health_uri /health
		health_interval 10s
	}
}
```

Si Coficab dispose déjà d'un répartiteur de charge (Nginx, équipement réseau, Azure), il peut s'y substituer.

### Réseau : fichiers fournis

Dans la configuration par défaut, `actionplan-api` partage le réseau de `auth-api` (`network_mode: "service:auth-api"`) : on ne peut
pas lancer plusieurs copies ainsi. Le fichier `deploy/docker-compose.scale.yml` (avec `deploy/Caddyfile.scale`) corrige cela **sans
toucher à la configuration par défaut** :

```
docker compose -f docker-compose.yml -f deploy/docker-compose.azure.yml -f deploy/docker-compose.scale.yml up -d --build --scale actionplan-web=3
```

- `actionplan-api` devient le **worker** (seul à lancer les tâches de fond) et passe sur le réseau normal ;
- `actionplan-web` : copies sans tâches de fond, nombre réglé par `--scale` ou `WEB_REPLICAS` ;
- `redis` relie les notifications en temps réel ;
- chaque copie joint l'API d'authentification par `http://auth-api:5119` et valide les jetons auprès de l'adresse publique
  (`PUBLIC_HOST`), comme `docker-compose.azure.yml` ;
- Caddy répartit les requêtes entre les **copies web** uniquement (le worker ne sert pas les utilisateurs) ; chaque copie est vue séparément (`dynamic a`), indispensable pour le cookie de collage SignalR.

**Ce fichier est validé syntaxiquement (`docker compose config`) mais n'a pas été démarré de bout en bout.** À essayer sur un
environnement de recette (connexion d'un utilisateur, notification reçue d'une autre copie) avant la production.

## 3. Séparer la base

Quand SQL Server sature : le déplacer sur sa propre machine (ou Azure SQL), avec sauvegardes automatiques (`deploy/backup-db.sh`),
puis éventuellement une copie en lecture seule pour les rapports.

## 4. Services IA

`ml-service` et `cv-service` sont indépendants : ils peuvent être multipliés derrière le même répartiteur. Le fichier du modèle
d'image (`best.pt`) et l'index des photos doivent alors être partagés.

## Ce qui a été vérifié

- Avec `RUN_BACKGROUND_JOBS=false`, l'API démarre et ne lance aucune tâche de fond (vérifié dans les journaux) ; par défaut, elle se
  comporte comme avant.
- Avec `REDIS_URL` renseigné, l'API se connecte à Redis et ses canaux SignalR y apparaissent.
- Les 419 tests de l'API passent.
- `deploy/docker-compose.scale.yml` : fusion avec les autres fichiers validée (`docker compose config`).
- **Non testé** : plusieurs copies en parallèle derrière un répartiteur, et le test de charge.

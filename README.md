# IoT Monitoring and Anomaly Detection Platform

Projet final DevOps & Cloud Computing, réalisé par un groupe de 5 étudiants.

## Description

Application distribuée qui simule des capteurs IoT, reçoit leurs mesures, les enregistre dans PostgreSQL et détecte les valeurs anormales. Le projet est livré avec Docker Compose, un pipeline Jenkins et un déploiement Kubernetes de la base de données.

## Architecture

```mermaid
flowchart LR
    S[sensor-simulator] -->|POST /measurements| I[ingestion-api :8000]
    I -->|POST /check| A[anomaly-service :8001]
    A -->|anomaly true ou false| I
    I -->|INSERT| P[(PostgreSQL :5432)]
```

### Flux de données

1. `sensor-simulator` envoie une mesure toutes les 5 secondes (capteurs `temp-1`, `temp-2`, `temp-3`).
2. `ingestion-api` transmet la mesure à `anomaly-service`.
3. `anomaly-service` répond `anomaly: true` si la valeur dépasse le seuil de 40.
4. `ingestion-api` enregistre la mesure dans `measurements`, et dans `anomalies` si c'est une anomalie.

## Services

- **sensor-simulator** : simule des capteurs et envoie des mesures.
- **ingestion-api** : reçoit et enregistre les mesures.
- **anomaly-service** : compare chaque mesure à un seuil.
- **postgres** : stocke les mesures et les anomalies.

## Technologies

- Python 3.11 et FastAPI
- PostgreSQL 16
- Docker et Docker Compose
- Jenkins
- Kubernetes (Minikube)
- pytest
- GitHub

## Structure du dépôt

| Dossier ou fichier | Contenu |
|---|---|
| `anomaly-service/` | Service de détection d'anomalies et ses tests |
| `ingestion-api/` | API d'ingestion, accès PostgreSQL et ses tests |
| `sensor-simulator/` | Simulateur de capteurs |
| `database/init.sql` | Création des tables et des index |
| `k8s/` | Manifests Kubernetes (ConfigMap, Secret exemple, PostgreSQL) |
| `docker-compose.yml` | Lancement local de toute la plateforme |
| `Jenkinsfile` | Pipeline d'intégration continue |
| `.env.example` | Modèle des variables d'environnement |

## Installation et exécution avec Docker Compose

**Prérequis :** Docker Desktop et Git.

1. Cloner le dépôt et se placer sur `dev` :

```bash
git clone https://github.com/senanimed/iot-monitoring-platform.git
cd iot-monitoring-platform
git checkout dev
```

2. Créer le fichier `.env` à partir du modèle, puis ouvrir `.env` et remplacer `change_me` par un mot de passe :

```cmd
copy .env.example .env
```

3. Démarrer les quatre services :

```bash
docker compose up --build -d
```

4. Ouvrir la documentation interactive :
   - API d'ingestion : http://localhost:8000/docs
   - Service d'anomalies : http://localhost:8001/docs

5. Vérifier les données :

```bash
docker compose exec postgres psql -U postgres -d iot_db -c "SELECT COUNT(*) FROM measurements;"
```

6. Arrêter sans perdre les données :

```bash
docker compose down
```

**Attention :** n'utilisez pas l'option `-v`, car elle supprime le volume de la base de données.

## API

| Méthode | Adresse | Rôle |
|---|---|---|
| GET | `/health` | État du service |
| POST | `/measurements` | Enregistre une mesure ; corps `{"sensor_id": "temp-1", "value": 45}` |
| GET | `/measurements` | Dernières mesures |
| GET | `/anomalies` | Dernières anomalies |

## Base de données

Deux tables sont utilisées :

- `measurements` : stocke les mesures reçues.
- `anomalies` : stocke les mesures considérées comme anormales, liées à la mesure d'origine.

Des index existent sur `measurements(sensor_id)`, `measurements(created_at)` et `anomalies(sensor_id)`.

Les données sont conservées dans le volume Docker `postgres_data`.

## Tests

Chaque service possède ses propres tests, exécutés avec pytest :

```bash
cd anomaly-service
python -m pytest -v

cd ../ingestion-api
python -m pytest -v
```

## Pipeline Jenkins

Le `Jenkinsfile` exécute les étapes suivantes :

1. **Checkout** : récupération du code depuis GitHub.
2. **Build** : préparation de l'environnement Python et installation des dépendances des deux services.
3. **Test** : exécution de pytest sur `anomaly-service` et `ingestion-api`.
4. **Docker Check** : vérification de l'accès à Docker.
5. **Build Docker Images** : construction des trois images, taguées avec le numéro du build.
6. **Tag Images** : ajout du tag `latest`.
7. **Push Images** : publication sur Docker Hub.

Si un test échoue, le pipeline s'arrête avant la construction des images.

## Registre d'images Docker Hub

Les images sont publiées sur Docker Hub avec le numéro du build et le tag `latest` :

- [iot-anomaly-service](https://hub.docker.com/r/monequipe/iot-anomaly-service)
- [iot-ingestion-api](https://hub.docker.com/r/monequipe/iot-ingestion-api)
- [iot-sensor-simulator](https://hub.docker.com/r/monequipe/iot-sensor-simulator)

## Kubernetes (Minikube)

PostgreSQL est déployé avec une ConfigMap, un Secret, un volume persistant (PVC de 1 Gi) et un Service interne.

Démarrer Minikube et appliquer les configurations :

```bash
minikube start
kubectl apply -f k8s/configmap.yaml
kubectl create secret generic iot-secret --from-literal=DB_PASSWORD=VOTRE_MOT_DE_PASSE
kubectl apply -f k8s/postgres.yaml
kubectl get pods
kubectl get pvc
```

Créer les tables dans le pod :

```cmd
type database\init.sql | kubectl exec -i deployment/postgres -- psql -U postgres -d iot_db
```

Le fichier `k8s/secret.example.yaml` est un modèle : le vrai mot de passe n'est jamais versionné.

Le test de persistance (suppression du pod, puis relecture des données) est décrit dans `k8s/NOTES.md`.

## Équipe et responsabilités

| Étudiant | Nom | Responsabilités |
|---|---|---|
| Étudiant 1 | Senani Mohamed | API et services : ingestion-api, enregistrement en base, simulateur |
| Étudiant 2 | Kendel Nesrine | Base de données PostgreSQL : index, contrôles, documentation |
| Étudiant 3 | Lafer Ikram | Docker et Docker Compose : healthcheck, variables d'environnement |
| Étudiant 4 | Bouchelaghem Yacine | Tests, Jenkins et registre d'images |
| Étudiant 5 | Malem Neila | Kubernetes : PostgreSQL, ConfigMap, Secret, PVC |

## Workflow Git

Le travail se fait sur la branche `dev`.

À la fin de chaque semaine, une Pull Request fusionne `dev` dans `main`.

Les fichiers `.env`, `venv` et les mots de passe ne doivent jamais être envoyés sur GitHub.

## Statut

Projet en cours de développement : l'application, la base de données, le pipeline Jenkins, la publication des images et PostgreSQL sur Kubernetes sont en place.
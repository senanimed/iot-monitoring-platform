
IoT Monitoring and Anomaly Detection Platform
Projet final DevOps & Cloud Computing, réalisé par un groupe de 5 étudiants.

Description
Application distribuée qui simule des capteurs IoT, reçoit leurs mesures, les enregistre dans PostgreSQL et détecte les valeurs anormales. Le projet est livré avec Docker Compose, un pipeline Jenkins de CI/CD (tests, images Docker, déploiement automatique) et un déploiement Kubernetes complet sur Minikube.

Architecture



Flux de données
sensor-simulator envoie une mesure toutes les 5 secondes (capteurs temp-1, temp-2, temp-3).

ingestion-api transmet la mesure à anomaly-service.

anomaly-service répond anomaly: true si la valeur dépasse le seuil de 40.

ingestion-api enregistre la mesure dans measurements, et dans anomalies si c'est une anomalie.

Services
sensor-simulator : simule des capteurs et envoie des mesures.

ingestion-api : reçoit et enregistre les mesures.

anomaly-service : compare chaque mesure à un seuil.

postgres : stocke les mesures et les anomalies.

Technologies
Python 3.11 et FastAPI

PostgreSQL 16

Docker et Docker Compose

Jenkins (CI/CD)

Kubernetes (Minikube) et kubectl

pytest

GitHub et Docker Hub

Structure du dépôt
Dossier ou fichier	Contenu
anomaly-service/	Service de détection d'anomalies et ses tests
ingestion-api/	API d'ingestion, accès PostgreSQL et ses tests
sensor-simulator/	Simulateur de capteurs
database/init.sql	Création des tables et des index (rejouable)
k8s/	Manifests Kubernetes (ConfigMap, Secret exemple, PostgreSQL, anomaly-service, ingestion-api, sensor-simulator) et NOTES.md
docs/VARIABLES.md	Variables d'environnement Docker Compose et Kubernetes
docker-compose.yml	Lancement local de toute la plateforme
Jenkinsfile	Pipeline d'intégration et de déploiement continus
.env.example	Modèle des variables d'environnement
Installation et exécution avec Docker Compose
Prérequis : Docker Desktop et Git.

Cloner le dépôt et se placer sur dev :

bash
git clone https://github.com/senanimed/iot-monitoring-platform.git
cd iot-monitoring-platform
git checkout dev
Créer le fichier .env à partir du modèle, puis ouvrir .env et remplacer change_me par un mot de passe :

cmd
copy .env.example .env
Démarrer les quatre services :

bash
docker compose up --build -d
Ouvrir la documentation interactive :

API d'ingestion : http://localhost:8000/docs

Service d'anomalies : http://localhost:8001/docs

Vérifier les données :

bash
docker compose exec postgres psql -U postgres -d iot_db -c "SELECT COUNT(*) FROM measurements;"
Arrêter sans perdre les données :

bash
docker compose down
Attention : n'utilisez pas l'option -v, car elle supprime le volume de la base de données.

API
Méthode	Adresse	Rôle
GET	/health	État du service et version ({"status": "ok", "version": "1.1"})
POST	/measurements	Enregistre une mesure ; corps {"sensor_id": "temp-1", "value": 45}
GET	/measurements	Dernières mesures
GET	/anomalies	Dernières anomalies
Si la base de données est injoignable, ingestion-api renvoie une erreur propre 503 (database unavailable). Si anomaly-service est injoignable, elle renvoie 502.

Base de données
Deux tables sont utilisées :

measurements : stocke les mesures reçues.

anomalies : stocke les mesures considérées comme anormales, liées à la mesure d'origine.

Des index existent sur measurements(sensor_id), measurements(created_at) et anomalies(sensor_id).

Le script database/init.sql est rejouable (IF NOT EXISTS). Les données sont conservées dans le volume Docker postgres_data (Compose) et dans le PVC postgres-pvc (Kubernetes).

Variables d'environnement
Les variables lues par le code (DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, ANOMALY_SERVICE_URL, INGESTION_API_URL, APP_VERSION) sont décrites pour Docker Compose et Kubernetes dans docs/VARIABLES.md. Aucun mot de passe réel n'est versionné : seuls .env.example et k8s/secret.example.yaml (avec change_me) sont dans le dépôt.

Tests
Chaque service possède ses propres tests, exécutés avec pytest :

bash
cd anomaly-service
python -m pytest -v


cd ../ingestion-api
python -m pytest -v
Pipeline Jenkins
Le pipeline démarre automatiquement : Jenkins interroge GitHub toutes les 2 minutes environ (Poll SCM) et lance un build quand main change.

Checkout : récupération du code depuis GitHub.

Prepare Version : calcul du tag NUMERO-IDENTIFIANTCOMMIT (par exemple 24-ab12cd3).

Build : environnement Python et dépendances des deux services.

Test : pytest sur anomaly-service et ingestion-api.

Docker Check : vérification de l'accès à Docker.

Build Docker Images : construction des trois images avec le tag de version.

Tag Images : ajout du tag latest et du nom du compte Docker Hub.

Push Images : publication sur Docker Hub.

Kubernetes Check : vérification de l'accès au cluster.

Deploy : kubectl set image sur les trois Deployments, puis kubectl rollout status pour attendre la fin de la mise à jour.

Si un test échoue, le pipeline s'arrête avant la construction des images : aucun déploiement n'est effectué.

Registre d'images Docker Hub
Les images sont publiées sur Docker Hub avec le tag de version NUMERO-IDENTIFIANTCOMMIT et le tag latest :

iot-anomaly-service

iot-ingestion-api

iot-sensor-simulator

Kubernetes (Minikube)
Quatre Deployments tournent dans le cluster : postgres (avec un volume persistant de 1 Gi), anomaly-service, ingestion-api et sensor-simulator. La configuration vient de la ConfigMap iot-config et du Secret iot-secret.

Ordre d'application, toujours fichier par fichier :

bash
minikube start
kubectl apply -f k8s/configmap.yaml
kubectl create secret generic iot-secret --from-literal=DB_PASSWORD=VOTRE_MOT_DE_PASSE
kubectl apply -f k8s/postgres.yaml
Créer les tables dans le pod PostgreSQL :

cmd
type database\init.sql | kubectl exec -i deployment/postgres -- psql -U postgres -d iot_db
Déployer les trois services applicatifs :

bash
kubectl apply -f k8s/anomaly-service.yaml
kubectl apply -f k8s/ingestion-api.yaml
kubectl apply -f k8s/sensor-simulator.yaml
kubectl get pods
Attention : n'utilisez jamais kubectl apply -f k8s/ (le modèle secret.example.yaml écraserait le vrai Secret) ni kubectl delete -f k8s/ (le volume de PostgreSQL serait supprimé).

Accès à l'API depuis le PC :

bash
kubectl port-forward service/ingestion-api 8000:8000
Puis ouvrir http://127.0.0.1:8000/docs. Une autre méthode est minikube service ingestion-api --url.

Scaling et reprise après incident :

bash
kubectl scale deployment/ingestion-api --replicas=2
kubectl delete pod NOM-DU-POD
kubectl get pods
Le Deployment recrée immédiatement un pod supprimé. Les tests de persistance, de scaling et de reprise sont décrits dans k8s/NOTES.md.

Mise à jour automatique : un push sur main déclenche le pipeline, qui publie de nouvelles images et met à jour les Deployments avec kubectl set image.

Équipe et responsabilités
Étudiant	Nom	Responsabilités
Étudiant 1	Senani Mohamed	API et services : ingestion-api, endpoint /health avec version, erreur 503, simulateur
Étudiant 2	Kendel Nesrine	Base de données PostgreSQL : index, contrôles, persistance sous Kubernetes, README et schéma
Étudiant 3	Lafer Ikram	Docker Compose, manifest ingestion-api, variables d'environnement, contrôle de sécurité
Étudiant 4	Bouchelaghem Yacine	Tests, Jenkins (tag par commit, déploiement, déclenchement automatique) et registre d'images
Étudiant 5	Malem Neila	Kubernetes : manifests anomaly-service et simulateur, scaling et reprise après incident
Workflow Git
Le travail se fait sur la branche dev.

À la fin de chaque semaine, une Pull Request fusionne dev dans main.

Les fichiers .env, venv et les mots de passe ne doivent jamais être envoyés sur GitHub.

Statut
Application, pipeline CI/CD complet et déploiement Kubernetes en place ; validation finale en semaine 4.
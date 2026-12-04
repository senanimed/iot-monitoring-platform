\# IoT Monitoring and Anomaly Detection Platform



Projet final DevOps \& Cloud Computing, réalisé par un groupe de 5 étudiants.



\## Description



Application distribuée qui simule des capteurs IoT, reçoit leurs mesures,

les enregistre dans PostgreSQL et détecte les valeurs anormales.



\## Architecture



Capteur simulé -> Ingestion API -> Anomaly Service -> PostgreSQL



\## Services



\- sensor-simulator : simule des capteurs et envoie des mesures

\- ingestion-api : reçoit et enregistre les mesures

\- anomaly-service : compare chaque mesure à un seuil

\- postgres : stocke les mesures et les anomalies



\## Technologies



\- Python et FastAPI

\- PostgreSQL

\- Docker et Docker Compose

\- Jenkins

\- Kubernetes (Minikube ou k3s)

\- GitHub



\## Équipe et responsabilités



| Étudiant | Rôle principal |

|---|---|

| Senani Mohamed  | API et services |

| Kendel Nesrine | Base de données PostgreSQL |

| Lafer Ikram | Docker et Docker Compose |

| Bouchelaghem Yacine | Tests et Jenkins |

| Malem Neila | Kubernetes |



\## Statut



Projet en cours de développement.


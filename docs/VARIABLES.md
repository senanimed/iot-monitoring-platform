\# Variables d'environnement : Docker Compose et Kubernetes



| Variable | Docker Compose | Kubernetes |

|---|---|---|

| DB\_HOST | postgres (nom du service Compose) | iot-config : postgres (nom du Service) |

| DB\_NAME | fichier .env | iot-config |

| DB\_USER | fichier .env | iot-config |

| DB\_PASSWORD | fichier .env (non versionne) | Secret iot-secret, cle DB\_PASSWORD |

| ANOMALY\_SERVICE\_URL | docker-compose.yml | iot-config |

| INGESTION\_API\_URL | docker-compose.yml (simulateur) | env du Deployment sensor-simulator |

| THRESHOLD | fichier .env | iot-config (utilise seulement si le code le lit) |

| APP\_VERSION | valeur par defaut du code | valeur par defaut du code |



Regles : aucun mot de passe reel dans le depot. Seuls .env.example et k8s/secret.example.yaml, avec change\_me, sont versionnes.


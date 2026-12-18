## Test de persistance (semaine 3)

- PVC postgres-pvc : Bound (1Gi, RWO)
- Pod postgres : Running
- Tables créées via database/init.sql : measurements, anomalies
- Test : INSERT ('temp-1', 25) → COUNT(*) = 1
- Suppression du pod → recréation automatique (nouveau nom)
- Après recréation : COUNT(*) = 1 → donnée conservée grâce au PVC
- Problème rencontré : storage-provisioner en CrashLoopBackOff (258 redémarrages)
- Solution : redémarrage de Minikube (minikube stop && minikube start)
## Déploiement de l'application (semaine 3)
Ordre d'application, toujours fichier par fichier :
1. kubectl apply -f k8s/configmap.yaml
2. kubectl create secret generic iot-secret --from-literal=DB_PASSWORD=iotpassword (une seule fois)
3. kubectl apply -f k8s/postgres.yaml
4. type database\init.sql | kubectl exec -i deployment/postgres -- psql -U postgres -d iot_db
5. kubectl apply -f k8s/anomaly-service.yaml
6. kubectl apply -f k8s/ingestion-api.yaml
7. kubectl apply -f k8s/sensor-simulator.yaml
Attention : ne jamais utiliser "kubectl apply -f k8s/" ni "kubectl delete -f k8s/".
Accès à l'API depuis le PC : kubectl port-forward service/ingestion-api 8000:8000
## Test de persistance (semaine 3)

- PVC postgres-pvc : Bound (1Gi, RWO)
- Pod postgres : Running
- Tables créées via database/init.sql : measurements, anomalies
- Test : INSERT ('temp-1', 25) → COUNT(*) = 1
- Suppression du pod → recréation automatique (nouveau nom)
- Après recréation : COUNT(*) = 1 → donnée conservée grâce au PVC
- Problème rencontré : storage-provisioner en CrashLoopBackOff (258 redémarrages)
- Solution : redémarrage de Minikube (minikube stop && minikube start)
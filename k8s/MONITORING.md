\# Monitoring Kubernetes



\## Journaux

\- `kubectl logs deployment/ingestion-api --tail=20` : affiche les 20 dernières lignes des logs du service d'ingestion.

\- `kubectl logs deployment/anomaly-service --tail=20` : affiche les logs du service de détection d'anomalies.

\- `kubectl logs deployment/sensor-simulator --tail=20` : affiche les logs du simulateur de capteurs.

\- `kubectl delete pod -l app=anomaly-service` : supprime le pod anomaly-service pour tester la résilience.

\- `kubectl logs deployment/sensor-simulator --tail=10` : vérifie le comportement du simulateur après incident.



\## État du cluster

\- `kubectl get pods -o wide` : liste les pods avec leurs IP et nœuds.

\- `kubectl get deployments` : liste les déploiements et réplicas.

\- `kubectl get services` : liste les services et ports.

\- `kubectl describe pod NOM-DU-POD` : détails d'un pod, sondes et événements.

\- `kubectl get events --sort-by=.metadata.creationTimestamp` : historique des événements trié par date.

\- `kubectl rollout history deployment/ingestion-api` : historique des déploiements.



\## CPU et mémoire

\- `minikube addons enable metrics-server` : active le serveur de métriques.

\- `kubectl top nodes` : consommation CPU/mémoire des nœuds.

\- `kubectl top pods` : consommation CPU/mémoire des pods.

  
## Prometheus et Grafana  
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts  
helm repo update  
helm install prometheus-stack prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace --set grafana.adminPassword=ChoisirUnMotDePasse  
kubectl get pods -n monitoring  
kubectl port-forward -n monitoring svc/prometheus-stack-grafana 3000:80  
kubectl port-forward -n monitoring svc/prometheus-operated 9090:9090 

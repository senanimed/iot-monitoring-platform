pipeline {
    agent any

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
    PYTHON        = 'C:\\Users\\HP\\AppData\\Local\\Programs\\Python\\Python312\\python.exe'
    REGISTRY_USER = 'monequipe'
    KUBECONFIG    = 'C:\\Users\\HP\\.kube\\config'
    PATH          = "C:\\Users\\HP\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin;C:\\minikube;${env.PATH}"
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Prepare Version') {
            steps {
                script {
                    def sha = bat(script: '@git rev-parse --short HEAD', returnStdout: true).trim()
                    env.IMAGE_TAG = "${env.BUILD_NUMBER}-${sha}"
                    echo "Image tag: ${env.IMAGE_TAG}"
                }
            }
        }

        stage('Build') {
            steps {
                dir('anomaly-service') {
                    bat '"%PYTHON%" -m venv venv'
                    bat 'venv\\Scripts\\python -m pip install --upgrade pip'
                    bat 'venv\\Scripts\\pip install -r requirements.txt'
                    bat 'venv\\Scripts\\pip install pytest httpx'
                }
                dir('ingestion-api') {
                    bat '"%PYTHON%" -m venv venv'
                    bat 'venv\\Scripts\\python -m pip install --upgrade pip'
                    bat 'venv\\Scripts\\pip install -r requirements.txt'
                    bat 'venv\\Scripts\\pip install pytest httpx'
                }
            }
        }

        stage('Test') {
            steps {
                dir('anomaly-service') {
                    bat 'venv\\Scripts\\python -m pytest -v'
                }
                dir('ingestion-api') {
                    bat 'venv\\Scripts\\python -m pytest -v'
                }
            }
        }

        stage('Docker Check') {
            steps { bat 'docker version' }
        }

        stage('Build Docker Images') {
            steps {
                bat 'docker build -t iot-anomaly-service:%IMAGE_TAG% anomaly-service'
                bat 'docker build -t iot-ingestion-api:%IMAGE_TAG% ingestion-api'
                bat 'docker build -t iot-sensor-simulator:%IMAGE_TAG% sensor-simulator'
            }
        }

        stage('Tag Images') {
            steps {
                bat 'docker tag iot-anomaly-service:%IMAGE_TAG% %REGISTRY_USER%/iot-anomaly-service:%IMAGE_TAG%'
                bat 'docker tag iot-anomaly-service:%IMAGE_TAG% %REGISTRY_USER%/iot-anomaly-service:latest'
                bat 'docker tag iot-ingestion-api:%IMAGE_TAG% %REGISTRY_USER%/iot-ingestion-api:%IMAGE_TAG%'
                bat 'docker tag iot-ingestion-api:%IMAGE_TAG% %REGISTRY_USER%/iot-ingestion-api:latest'
                bat 'docker tag iot-sensor-simulator:%IMAGE_TAG% %REGISTRY_USER%/iot-sensor-simulator:%IMAGE_TAG%'
                bat 'docker tag iot-sensor-simulator:%IMAGE_TAG% %REGISTRY_USER%/iot-sensor-simulator:latest'
            }
        }

        stage('Push Images') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    bat 'echo %DH_PASS%| docker login -u %DH_USER% --password-stdin'
                    bat 'docker push %REGISTRY_USER%/iot-anomaly-service:%IMAGE_TAG%'
                    bat 'docker push %REGISTRY_USER%/iot-anomaly-service:latest'
                    bat 'docker push %REGISTRY_USER%/iot-ingestion-api:%IMAGE_TAG%'
                    bat 'docker push %REGISTRY_USER%/iot-ingestion-api:latest'
                    bat 'docker push %REGISTRY_USER%/iot-sensor-simulator:%IMAGE_TAG%'
                    bat 'docker push %REGISTRY_USER%/iot-sensor-simulator:latest'
                    bat 'docker logout'
                }
            }
        }

        stage('Kubernetes Check') {
            steps {
                bat 'kubectl version --client'
                bat 'kubectl get nodes'
            }
        }

        stage('Deploy') {
            steps {
                bat 'kubectl set image deployment/anomaly-service anomaly-service=%REGISTRY_USER%/iot-anomaly-service:%IMAGE_TAG%'
                bat 'kubectl set image deployment/ingestion-api ingestion-api=%REGISTRY_USER%/iot-ingestion-api:%IMAGE_TAG%'
                bat 'kubectl set image deployment/sensor-simulator sensor-simulator=%REGISTRY_USER%/iot-sensor-simulator:%IMAGE_TAG%'
                bat 'kubectl rollout status deployment/anomaly-service --timeout=180s'
                bat 'kubectl rollout status deployment/ingestion-api --timeout=180s'
                bat 'kubectl rollout status deployment/sensor-simulator --timeout=180s'
                bat 'kubectl get pods'
            }
        }
    }

    post {
        success { echo "Deployed version ${env.IMAGE_TAG}" }
        failure { echo 'Pipeline failed: no deployment was done after the failing stage' }
    }
}
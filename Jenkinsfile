pipeline {
    agent any

        environment {
        PYTHON = 'C:\\Users\\HP\\AppData\\Local\\Programs\\Python\\Python311\\python.exe'
        PATH = "C:\\Users\\HP\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin;${env.PATH}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build') {
            steps {
                dir('anomaly-service') {
                    bat '"%PYTHON%" -m venv venv'
                    bat 'venv\\Scripts\\python -m pip install --upgrade pip'
                    bat 'venv\\Scripts\\pip install -r requirements.txt'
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
            steps {
                bat 'docker version'
            }
        }

        stage('Build Docker Images') {
            steps {
                bat 'docker build -t iot-anomaly-service:%BUILD_NUMBER% anomaly-service'
                bat 'docker build -t iot-ingestion-api:%BUILD_NUMBER% ingestion-api'
                bat 'docker build -t iot-sensor-simulator:%BUILD_NUMBER% sensor-simulator'
            }
        }

        stage('Tag Images') {
            steps {
                bat 'docker tag iot-anomaly-service:%BUILD_NUMBER% iot-anomaly-service:latest'
                bat 'docker tag iot-ingestion-api:%BUILD_NUMBER% iot-ingestion-api:latest'
                bat 'docker tag iot-sensor-simulator:%BUILD_NUMBER% iot-sensor-simulator:latest'
                bat 'docker images --filter "reference=iot-*"'
            }
        }
                stage('Push Images') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    bat '@echo %DH_PASS%| docker login -u %DH_USER% --password-stdin'

                    bat 'docker tag iot-anomaly-service:%BUILD_NUMBER% %DH_USER%/iot-anomaly-service:%BUILD_NUMBER%'
                    bat 'docker tag iot-anomaly-service:%BUILD_NUMBER% %DH_USER%/iot-anomaly-service:latest'
                    bat 'docker tag iot-ingestion-api:%BUILD_NUMBER% %DH_USER%/iot-ingestion-api:%BUILD_NUMBER%'
                    bat 'docker tag iot-ingestion-api:%BUILD_NUMBER% %DH_USER%/iot-ingestion-api:latest'
                    bat 'docker tag iot-sensor-simulator:%BUILD_NUMBER% %DH_USER%/iot-sensor-simulator:%BUILD_NUMBER%'
                    bat 'docker tag iot-sensor-simulator:%BUILD_NUMBER% %DH_USER%/iot-sensor-simulator:latest'

                    bat 'docker push %DH_USER%/iot-anomaly-service:%BUILD_NUMBER%'
                    bat 'docker push %DH_USER%/iot-anomaly-service:latest'
                    bat 'docker push %DH_USER%/iot-ingestion-api:%BUILD_NUMBER%'
                    bat 'docker push %DH_USER%/iot-ingestion-api:latest'
                    bat 'docker push %DH_USER%/iot-sensor-simulator:%BUILD_NUMBER%'
                    bat 'docker push %DH_USER%/iot-sensor-simulator:latest'

                    bat 'docker logout'
                }
            }
        }
    }
}
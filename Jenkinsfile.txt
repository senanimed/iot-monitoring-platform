pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build') {
            steps {
                dir('anomaly-service') {
                    bat 'python -m venv venv'
                    bat 'venv\\Scripts\\python -m pip install --upgrade pip'
                    bat 'venv\\Scripts\\pip install -r requirements.txt'
                }
            }
        }

        stage('Test') {
            steps {
                dir('anomaly-service') {
                    bat 'venv\\Scripts\\python -m pytest -v'
                }
            }
        }
    }
}
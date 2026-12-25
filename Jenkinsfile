def SERVICES = ['user-service', 'product-service', 'order-service', 'frontend']

pipeline {
    agent any

    triggers { githubPush() }

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '15'))
        skipDefaultCheckout()
    }

    parameters {
        booleanParam(name: 'RUN_CLEANUP', defaultValue: false, description: 'Delete the app, monitoring and local images at the end')
        string(name: 'CLEANUP_DELAY_MINUTES', defaultValue: '10', description: 'Time to check the app and dashboards before cleanup')
    }

    environment {
        DOCKERHUB = credentials('dockerhub-creds')
        TAG = "v${env.BUILD_NUMBER}"
    }

    stages {
        stage('1. Code Fetch') {
            steps {
                script { env.GIT_BRANCH = checkout(scm).GIT_BRANCH }
                sh '''
                    rm -rf reports && mkdir -p reports/unit reports/screenshots
                    echo "Repository : $(git config --get remote.origin.url)"
                    echo "Branch     : ${GIT_BRANCH:-unknown}"
                    echo "Commit     : $(git log -1 --format='%h %an: %s')"
                    git status
                    echo "Checkout status: SUCCESS"
                '''
            }
        }

        stage('2. Build') {
            agent { docker { image 'python:3.12-slim'; reuseNode true } }
            environment { HOME = "${env.WORKSPACE}" }
            steps {
                script {
                    SERVICES.each { s ->
                        sh """
                            cd services/${s}
                            rm -rf .venv && python -m venv .venv
                            .venv/bin/pip install --no-cache-dir -q -r requirements-dev.txt
                            .venv/bin/pip check
                            python -m compileall -q *.py
                            echo "${s}: build OK"
                        """
                    }
                }
            }
        }

        stage('3. Unit Tests') {
            agent { docker { image 'python:3.12-slim'; reuseNode true } }
            environment { HOME = "${env.WORKSPACE}" }
            steps {
                script {
                    SERVICES.each { s ->
                        sh "cd services/${s} && .venv/bin/python -m pytest -v --cov=. --cov-report=term --junitxml=../../reports/unit/${s}.xml tests"
                    }
                }
            }
            post { always { junit 'reports/unit/*.xml' } }
        }

        stage('4. Docker Images') {
            steps {
                script {
                    docker.withRegistry('https://index.docker.io/v1/', 'dockerhub-creds') {
                        SERVICES.each { s ->
                            def image = docker.build("${env.DOCKERHUB_USR}/shopops-${s}:${env.TAG}", "services/${s}")
                            image.push()
                            image.push('latest')
                        }
                    }
                }
            }
        }

        stage('5. Functional Tests') {
            environment {
                REGISTRY = "${env.DOCKERHUB_USR}"
                COMPOSE = 'docker compose -p shopops-test -f docker-compose.test.yml'
            }
            steps {
                sh '''
                    export HOST_UID=$(id -u) HOST_GID=$(id -g)
                    $COMPOSE --profile tests build tests
                    $COMPOSE up -d --no-build --wait --wait-timeout 240
                    $COMPOSE run --rm tests
                '''
            }
            post {
                always {
                    sh '$COMPOSE logs --no-color > reports/compose.log 2>&1 || true; $COMPOSE --profile tests down -v || true'
                    junit allowEmptyResults: true, testResults: 'reports/functional.xml'
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/functional.html, reports/screenshots/*.png, reports/compose.log'
                }
            }
        }

        stage('6. Kubernetes Deployment') {
            steps {
                sh '''
                    minikube status || minikube start --driver=docker --container-runtime=containerd
                    bash scripts/deploy.sh "$DOCKERHUB_USR" "$TAG"
                    bash scripts/smoke-test.sh
                '''
            }
            post {
                failure { sh 'kubectl -n shopops get pods; kubectl -n shopops get events --sort-by=.lastTimestamp | tail -30' }
            }
        }

        stage('7. Prometheus and Grafana') {
            steps {
                sh '''
                    bash scripts/deploy-monitoring.sh
                    IP=$(minikube ip)
                    curl -fsS --retry 10 --retry-delay 3 --retry-all-errors "http://$IP:30090/-/ready"
                    curl -fsS --retry 10 --retry-delay 3 --retry-all-errors "http://$IP:30030/api/health"
                '''
            }
        }

        stage('8. Cleanup') {
            when { expression { params.RUN_CLEANUP } }
            steps {
                echo "Waiting ${params.CLEANUP_DELAY_MINUTES} minutes before cleanup"
                sleep time: params.CLEANUP_DELAY_MINUTES.toInteger(), unit: 'MINUTES'
                sh 'bash scripts/cleanup.sh "$DOCKERHUB_USR"'
            }
        }
    }

    post {
        success { echo "Pipeline succeeded: ${env.TAG}" }
        failure { echo 'Pipeline failed. Stages after the failed one were skipped.' }
    }
}

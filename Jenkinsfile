// =====================================================================
//  AI-CHATBOT  —  End-to-End CI/CD Pipeline
// ---------------------------------------------------------------------
//  Flow:
//    Checkout (GitHub)  ->  Setup  ->  Lint  ->  Unit/E2E Tests
//    ->  SonarQube (Sonar Scanner)  ->  Quality Gate
//    ->  Security Scans (Bandit / OWASP Dependency-Check / Trivy FS)
//    ->  Docker Build  ->  Trivy Image Scan  ->  Push to DockerHub
//    ->  Deploy (Kubernetes)
//
//  Required Jenkins configuration:
//    - Credentials:
//        * dockerhub-creds   (Username/Password)  -> your DockerHub login
//        * github-creds      (Username/Token)     -> optional for private repos
//        * sonar-token       (Secret text)        -> SonarQube auth token
//    - Tools (Manage Jenkins > Tools):
//        * SonarScanner named 'sonar-scanner'
//    - Plugins: Docker Pipeline, SonarQube Scanner, OWASP Dependency-Check,
//               Pipeline Utility Steps
//    - A SonarQube server configured as 'SonarQube' (Manage Jenkins > System)
//    - 'trivy', 'docker', 'python3' available on the agent
// =====================================================================

pipeline {
    agent any

    environment {
        // ---- Customize these ----
        DOCKERHUB_USER  = 'srikanth454'
        IMAGE_NAME      = 'ai-chatbot'
        IMAGE_TAG       = "${BUILD_NUMBER}"
        IMAGE_FULL      = "${DOCKERHUB_USER}/${IMAGE_NAME}"
        SONAR_PROJECT   = 'AI-CHATBOT'
        // --------------------------
        SCANNER_HOME    = tool 'sonar-scanner'
    }

    options {
        timestamps()
        timeout(time: 60, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
        disableConcurrentBuilds()
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Fetching source code from GitHub...'
                checkout scm
                sh 'git log -1 --oneline || true'
            }
        }

        stage('Setup Python Env') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements-dev.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    . .venv/bin/activate
                    # Fail the build on syntax errors / undefined names; warn on style.
                    flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
                    flake8 . --count --exit-zero --max-line-length=120 --statistics
                '''
            }
        }

        stage('Unit & E2E Tests') {
            steps {
                sh '''
                    . .venv/bin/activate
                    pytest -v --junitxml=test-results/results.xml \
                           --cov=. --cov-report=xml:coverage.xml
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'test-results/results.xml'
                }
            }
        }

        stage('SonarQube Analysis') {
            steps {
                withSonarQubeEnv('SonarQube') {
                    sh '''
                        ${SCANNER_HOME}/bin/sonar-scanner \
                          -Dsonar.projectKey=${SONAR_PROJECT} \
                          -Dsonar.sources=. \
                          -Dsonar.python.coverage.reportPaths=coverage.xml
                    '''
                }
            }
        }

        stage('Quality Gate') {
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        stage('Security: Bandit (SAST)') {
            steps {
                sh '''
                    . .venv/bin/activate
                    bandit -r . -x ./tests,./.venv -f json -o bandit-report.json || true
                    bandit -r . -x ./tests,./.venv || true
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: 'bandit-report.json', allowEmptyArchive: true
                }
            }
        }

        stage('Security: Dependency-Check (SCA)') {
            steps {
                dependencyCheck additionalArguments: '--scan . --format HTML --format XML --disableYarnAudit',
                                odcInstallation: 'dependency-check'
            }
            post {
                always {
                    dependencyCheckPublisher pattern: 'dependency-check-report.xml'
                    archiveArtifacts artifacts: 'dependency-check-report.*', allowEmptyArchive: true
                }
            }
        }

        stage('Security: Trivy Filesystem Scan') {
            steps {
                sh '''
                    trivy fs --severity HIGH,CRITICAL --no-progress \
                         --format table --output trivy-fs-report.txt . || true
                    cat trivy-fs-report.txt || true
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: 'trivy-fs-report.txt', allowEmptyArchive: true
                }
            }
        }

        stage('Docker Build') {
            steps {
                sh '''
                    docker build -t ${IMAGE_FULL}:${IMAGE_TAG} -t ${IMAGE_FULL}:latest .
                '''
            }
        }

        stage('Security: Trivy Image Scan') {
            steps {
                sh '''
                    trivy image --severity HIGH,CRITICAL --no-progress \
                         --format table --output trivy-image-report.txt \
                         ${IMAGE_FULL}:${IMAGE_TAG} || true
                    cat trivy-image-report.txt || true
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: 'trivy-image-report.txt', allowEmptyArchive: true
                }
            }
        }

        stage('Push to DockerHub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DH_USER',
                    passwordVariable: 'DH_PASS')]) {
                    sh '''
                        echo "${DH_PASS}" | docker login -u "${DH_USER}" --password-stdin
                        docker push ${IMAGE_FULL}:${IMAGE_TAG}
                        docker push ${IMAGE_FULL}:latest
                        docker logout
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            when {
                branch 'main'
            }
            steps {
                sh '''
                    # Point the deployment at the freshly pushed image, then apply.
                    sed -i "s#image: .*#image: ${IMAGE_FULL}:${IMAGE_TAG}#" chat_bot.yaml
                    kubectl apply -f chat_bot.yaml
                    kubectl rollout status deployment/devops-chatbot --timeout=120s || true
                '''
            }
        }
    }

    post {
        always {
            echo 'Cleaning up local Docker images...'
            sh 'docker rmi ${IMAGE_FULL}:${IMAGE_TAG} ${IMAGE_FULL}:latest || true'
            cleanWs()
        }
        success {
            echo "✅ Pipeline succeeded — pushed ${IMAGE_FULL}:${IMAGE_TAG} to DockerHub."
        }
        failure {
            echo '❌ Pipeline failed — check the stage logs above.'
        }
    }
}

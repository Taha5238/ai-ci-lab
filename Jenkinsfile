pipeline {
    agent any

    triggers {
        pollSCM('H/2 * * * *')   // check GitHub for new commits every 2 minutes
    }

    environment {
        AI_TOKEN = credentials('ai-token')   // Jenkins secret text (Step 4)
        VENV = "${WORKSPACE}/.venv"
    }

    stages {
        stage('Setup') {
            steps {
                sh '''
                    python3 -m venv "$VENV"
                    . "$VENV/bin/activate"
                    pip install -q -r requirements.txt
                    mkdir -p reports
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '. "$VENV/bin/activate" && ruff check .'
            }
        }

        stage('Test') {
            steps {
                sh '''
                    . "$VENV/bin/activate"
                    status=0
                    pytest --junitxml=reports/junit.xml --cov=app --cov-report=term --cov-fail-under=90 > reports/pytest.log 2>&1 || status=$?
                    cat reports/pytest.log
                    exit $status
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'reports/junit.xml'
                }
            }
        }

        stage('AI Review') {
            steps {
                sh '. "$VENV/bin/activate" && python ai/ai_review.py --base HEAD~1 --out reports/ai_review.md'
            }
        }
    }

    post {
        failure {
            sh '. "$VENV/bin/activate" && python ai/ai_explain_failure.py reports/pytest.log --out reports/ai_failure_report.md || true'
        }
        always {
            archiveArtifacts artifacts: 'reports/*', allowEmptyArchive: true
        }
    }
}
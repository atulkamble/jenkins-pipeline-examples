sudo systemctl status jenkins 
sudo systemctl start jenkins 
sudo systemctl enable jenkins 

// First Jenkins Pipeline

1) jenkins server - login - http://13.218.225.17:8080/
2) create pipeline - mypipeline
3) Description - my testing pipeline
pipeline {
    agent any
    stages {
        stage('Hello') {
            steps {
                echo 'Hello World'
            }
        }
    }
}
4) Build Now 
5) #1 >> Console Output
6) Check output

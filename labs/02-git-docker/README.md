# Lab 02 · Git and Docker

**Goal.** Build and verify a container image from the checked-out Git revision.

## Prerequisites and job setup

Complete [Lab 01](../01-git/README.md). Install Docker on the Linux agent and verify `docker info` as the agent account. The agent needs access to the Docker daemon and the registry that supplies `alpine:3.22`. Docker daemon access grants elevated host privileges, so use a dedicated agent for trusted lab jobs.

Use script path `labs/02-git-docker/Jenkinsfile`. The Jenkinsfile uses the Docker CLI through `sh`.

## Run locally or in Jenkins

From the repository root:

```bash
image="jenkins-git-docker:$(git rev-parse HEAD)"
docker build -t "$image" labs/02-git-docker
docker run --rm "$image"
```

Expect `Hello from Jenkins and Docker`. Jenkins builds the same image and compares its stdout with that expected message. The Dockerfile runs the container as a non-root user. The Git SHA in the tag identifies the source revision, and the image stays on the Docker host after the build. Remove a local copy with `docker image rm "$image"` when finished.

If Docker returns permission denied, check daemon access for the Jenkins agent account. If the pull fails, check registry connectivity on the Docker host. If the smoke test fails, run the image directly to inspect its output.

Next · [Java and Maven](../03-java-maven/README.md)

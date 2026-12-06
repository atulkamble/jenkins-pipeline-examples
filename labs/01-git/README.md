# Lab 01 · Git checkout

**Goal.** Check out the revision associated with a Jenkins job and confirm which commit ran.

## Prerequisites and job setup

Use a Linux Jenkins agent with Git and the Jenkins Pipeline and Git plugins. Create a Pipeline job using **Pipeline script from SCM**, select **Git**, and use the repository URL, branch `*/main`, and script path `labs/01-git/Jenkinsfile`. For a private fork, select a Jenkins SCM credential in the job.

## Run and verify

1. Select **Build Now**, then open **Console Output**.
2. **Checkout** clears the current workspace, checks out `scm`, and prints the abbreviated commit SHA and subject. The Jenkinsfile disables the implicit workspace checkout so this explicit stage handles it.
3. **Verify checkout** prints the working-tree status and reads `message.txt`. Expect `Git checkout completed.` and a successful build. An empty status output means the worktree is clean.

To reproduce the Git checks from a local clone:

```bash
git log -1 --oneline
git status --short
cat labs/01-git/message.txt
```

If Jenkins cannot load the script, check the configured branch and script path. If the checkout stage fails, check the agent's repository access and run `git --version` as the agent user.

Next · [Git and Docker](../02-git-docker/README.md)

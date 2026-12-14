# GitHub Actions Documentation

## Introduction

GitHub Actions is a platform for automating software
development workflows.

Common use cases include:

- Continuous integration.
- Automated testing.
- Building container images.
- Continuous deployment.
- Scheduled maintenance.

Workflow files are stored in the .github/workflows/
directory of a repository.

Workflows are defined using YAML.

## Workflows and Events

A workflow is an automated process containing one
or more jobs.

Workflows can be triggered by events including:

- push
- pull_request
- workflow_dispatch
- schedule
- workflow_call

```yaml
name: Continuous Integration

on:
    push:
        branches: [main]
    pull_request:
        branches: [main]
```

workflow_dispatch enables manual workflow execution.

workflow_call allows a workflow to be called as a
reusable workflow.

Scheduled workflows use cron expressions and normally
operate in UTC unless another supported timezone is configured.

## Jobs and Steps

A job is a collection of steps executed on a runner.

Jobs run independently and in parallel by default
when runners are available.

Steps within a job execute sequentially.

```yaml
jobs:
    test:
        runs-on: ubuntu-latest
        steps:
            - uses: actions/checkout@v4

            - name: Run tests
              run: npm test
```

The uses keyword executes an action.

The run keyword executes shell commands.

The needs keyword defines job dependencies.

```yaml
jobs:
    test:
        runs-on: ubuntu-latest
        steps:
            - run: echo "Testing"

    deploy:
        needs: test
        runs-on: ubuntu-latest
        steps:
            - run: echo "Deploying"
```

The deploy job normally runs only after the test job
completes successfully.

## Runners

A runner is a machine that executes workflow jobs.

GitHub Actions supports GitHub-hosted and self-hosted runners.

GitHub-hosted runners provide managed execution environments.

Self-hosted runners are machines maintained by users
or organizations.

```yaml
jobs:
    deploy:
        runs-on: self-hosted
        steps:
            - run: docker compose up -d
```

Self-hosted runners can access private infrastructure
and locally installed software.

Their owners are responsible for operating system updates,
runner maintenance and execution environment security.

Self-hosted runners may retain filesystem state between jobs.

Untrusted pull request code should not be executed on
privileged production runners.

## Secrets and Variables

Secrets store sensitive values used by workflows.

```yaml
steps:
    - name: Authenticate
      env:
          API_TOKEN: ${{ secrets.API_TOKEN }}
      run: ./authenticate.sh
```

Repository variables store non-sensitive configuration.

Secrets can be configured at repository, organization
or environment scope.

Secrets should not be printed to workflow logs.

Automatic secret masking is not a complete protection
against accidental disclosure.

## Permissions

GitHub Actions provides a GITHUB_TOKEN for workflow
operations involving the repository.

The permissions keyword controls token permissions.

```yaml
permissions:
    contents: read
```

Workflows should follow the principle of least privilege.

Only permissions required by a workflow should be granted.

OpenID Connect allows supported cloud providers to issue
short-lived credentials to workflows without requiring
long-lived cloud access keys.

## Artifacts and Caching

Artifacts preserve files produced during workflow execution.

Examples include:

- Test reports.
- Compiled binaries.
- Coverage reports.
- Build outputs.

```yaml
- uses: actions/upload-artifact@v4
  with:
      name: test-report
      path: reports/
```

Dependency caching improves workflow performance by
reusing files from previous runs.

Artifacts are primarily used to preserve or transfer
workflow outputs.

Caches are primarily used to accelerate repeated work.

Caches should not contain sensitive credentials.

## Matrix Builds

Matrix strategies execute jobs across multiple
configuration combinations.

```yaml
jobs:
    test:
        strategy:
            matrix:
                python-version: ['3.11', '3.12', '3.13']

        runs-on: ubuntu-latest

        steps:
            - uses: actions/checkout@v4

            - uses: actions/setup-python@v5
              with:
                  python-version: ${{ matrix.python-version }}

            - run: pip install -r requirements.txt
            - run: pytest
```

This configuration creates three job variants.

Matrix builds are useful for testing compatibility across
language versions and operating systems.

## Docker Image Builds

GitHub Actions can build and publish Docker images
to container registries.

```yaml
steps:
    - uses: actions/checkout@v4

    - uses: docker/setup-buildx-action@v3

    - uses: docker/login-action@v3
      with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_TOKEN }}

    - uses: docker/build-push-action@v6
      with:
          context: .
          push: true
          tags: example/api:latest
```

Registry authentication is generally required to push images.

Public images can generally be pulled without authentication,
subject to registry policies and rate limits.

Commit-specific image tags improve deployment traceability.

Mutable tags such as latest can point to different images
over time.

## Continuous Deployment

A deployment workflow can run after successful tests
and image publication.

```yaml
jobs:
    deploy:
        runs-on: self-hosted

        steps:
            - name: Pull images
              run: docker compose pull

            - name: Deploy services
              run: docker compose up -d

            - name: Verify services
              run: docker compose ps
```

Production deployment workflows should consider:

- Database migrations.
- Application health checks.
- Rollback strategies.
- Deployment concurrency.
- Secret management.

A successful container startup does not necessarily
mean the application is ready to serve requests.

## Concurrency

Concurrency groups control simultaneous workflow
or job execution.

```yaml
concurrency:
    group: production-deployment
    cancel-in-progress: false
```

This configuration prevents multiple running deployments
from executing concurrently within the same group.

A concurrency group permits at most one running and
one pending workflow or job.

A newer pending run can replace an existing pending run.

Setting cancel-in-progress to true allows a newer run
to cancel an existing running execution.

## Reusable Workflows

Reusable workflows reduce duplication across workflow files.

A reusable workflow declares the workflow_call trigger.

```yaml
name: Reusable Tests

on:
    workflow_call:

jobs:
    test:
        runs-on: ubuntu-latest
        steps:
            - uses: actions/checkout@v4
            - run: npm test
```

Another workflow can invoke it at the job level.

```yaml
jobs:
    test:
        uses: ./.github/workflows/reusable-tests.yml
```

Reusable workflows can accept inputs and secrets.

## Branch Protection

Branch protection rules can restrict changes to
important branches.

Common requirements include:

- Successful status checks.
- Pull request reviews.
- Restrictions on force pushes.
- Restrictions on branch deletion.

Required status checks can prevent merging when
automated tests fail.

Pull request review requirements can prevent a solo
developer from merging their own changes without
another eligible reviewer or an allowed bypass.

## Troubleshooting

Workflow logs provide execution output for individual steps.

Common failure causes include:

- Missing secrets.
- Insufficient token permissions.
- Incorrect working directories.
- Unavailable runners.
- Missing dependencies.
- Network connectivity problems.
- Incorrect Docker permissions.

A queued job may indicate that no matching runner
is currently available.

A self-hosted runner must be connected and have labels
matching the workflow's runs-on configuration.

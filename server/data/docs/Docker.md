# Docker Documentation

## Introduction

Docker is a platform for packaging and running applications
inside containers.

Containers share the host operating system kernel while
maintaining isolated execution environments.

Unlike traditional virtual machines, containers do not normally
require a separate guest operating system for each application.

## Images and Containers

A Docker image is a read-only template containing application
code, dependencies and runtime configuration.

A container is a running or stopped instance of an image.

Multiple containers can be created from the same image.

```bash
docker pull nginx:alpine
docker run -d --name web -p 8080:80 nginx:alpine
```

The command maps host port 8080 to container port 80.

The -d option runs the container in detached mode.

## Dockerfile

A Dockerfile contains instructions for building an image.

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "5000"]
```

Common Dockerfile instructions include:

- FROM: Selects the base image.
- WORKDIR: Sets the working directory.
- COPY: Copies files into the image.
- RUN: Executes commands during image construction.
- ENV: Defines environment variables.
- EXPOSE: Documents the intended container port.
- CMD: Defines the default command.
- ENTRYPOINT: Defines the main executable.
- USER: Sets the execution user.

EXPOSE does not automatically publish a port on the host.

## Image Layers and Build Cache

Docker images consist of filesystem layers.

Docker can reuse cached build layers when their inputs
have not changed.

Dependency files should generally be copied before application
source code to avoid unnecessary dependency installation.

A .dockerignore file excludes unnecessary files from the
build context.

Examples include:

- .git
- node_modules
- .venv
- Local environment files

## Multi-stage Builds

Multi-stage builds use multiple FROM instructions.

They allow build tools and intermediate artifacts to remain
outside the final runtime image.

This can reduce image size and the number of unnecessary
packages included in production.

## Storage

Container writable layers are not suitable for durable
application data.

Data in a writable layer is lost when its container is removed.

Docker supports three common storage mechanisms:

### Named Volumes

Volumes are managed by Docker and can persist independently
of individual containers.

```bash
docker volume create postgres_data
```

### Bind Mounts

Bind mounts map a host filesystem path into a container.

```bash
docker run -v /srv/data:/app/data nginx
```

Bind mounts depend on the host filesystem structure.

### tmpfs Mounts

On Linux, tmpfs mounts provide temporary memory-backed storage.
Their contents do not persist after the container stops.

## Networking

Docker provides several network drivers.

The bridge driver is commonly used for standalone containers.

Containers connected to the same user-defined bridge network
can communicate using container names.

The host network driver removes network isolation between
a container and the host on supported platforms.

The none network driver disables normal external container
network connectivity.

Inside a container, localhost refers to that container's
own network namespace under normal bridge networking.

## Docker Compose

Docker Compose defines and manages multi-container applications.

```yaml
services:
    api:
        build: .
        ports:
            - '5000:5000'
        environment:
            DATABASE_HOST: postgres
        depends_on:
            postgres:
                condition: service_healthy

    postgres:
        image: postgres:16-alpine
        environment:
            POSTGRES_PASSWORD: example
        volumes:
            - postgres_data:/var/lib/postgresql/data
        healthcheck:
            test: ['CMD-SHELL', 'pg_isready -U postgres']
            interval: 10s
            timeout: 5s
            retries: 5

volumes:
    postgres_data:
```

Compose services can communicate using their service names
when connected to the same Compose network.

depends_on with service_healthy can wait for a dependency
to pass its configured health check during startup.

It does not guarantee that the dependency remains healthy.

## Resource Limits

Docker containers can be assigned CPU and memory limits.

```bash
docker run --memory=256m --cpus=1 nginx
```

The memory limit restricts container memory consumption.

The CPU option limits available CPU execution capacity.

The --pids-limit option restricts the number of processes
and threads available inside a container.

## Container Security

Recommended security practices include:

- Running applications as non-root users.
- Dropping unnecessary Linux capabilities.
- Using read-only root filesystems where possible.
- Applying CPU and memory limits.
- Avoiding privileged containers.
- Avoiding unnecessary Docker socket mounts.
- Keeping base images updated.

Access to the Docker daemon socket can provide highly
privileged control over the host.

Containers alone should not be considered a complete security
boundary for executing arbitrary untrusted code.

## Monitoring and Troubleshooting

Common commands include:

```bash
docker ps
docker logs web
docker inspect web
docker stats
docker exec -it web sh
docker compose logs -f
```

docker stats displays resource consumption.

docker inspect provides detailed container configuration
and runtime state.

A Docker health check reports application health but does not
automatically restart an unhealthy standalone container.

Restart policies primarily respond to container termination.

# Kubernetes Documentation

## Introduction

Kubernetes is a container orchestration platform that
automates deployment, scaling and management of
containerized applications.

A Kubernetes cluster consists of a control plane and
worker nodes.

The control plane manages cluster state.

Worker nodes execute application workloads.

## Control Plane Components

The Kubernetes API server exposes the Kubernetes API.

etcd is a distributed key-value store used to maintain
cluster state.

The scheduler assigns unscheduled Pods to suitable nodes.

The controller manager runs controllers that reconcile
actual cluster state with desired state.

The kubelet runs on worker nodes and ensures that
assigned Pod containers are running as specified.

## Pods

A Pod is the smallest deployable computing unit
in Kubernetes.

A Pod can contain one or more containers.

Containers within a Pod share its network namespace
and can communicate using localhost.

Containers can share storage through Pod volumes.

Pods are generally considered replaceable resources.

A replacement Pod may receive a different IP address.

## Deployments

A Deployment manages replicated application Pods through
ReplicaSets.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
    name: api
spec:
    replicas: 3
    selector:
        matchLabels:
            app: api
    template:
        metadata:
            labels:
                app: api
        spec:
            containers:
                - name: api
                  image: example/api:1.0.0
                  ports:
                      - containerPort: 5000
```

The replicas field defines the desired number of Pods.

Deployments support rolling updates and rollback.

A Deployment controller attempts to maintain the desired
number of replicas.

## Services

A Service provides a stable network endpoint for
a set of Pods.

Services commonly select Pods using labels.

```yaml
apiVersion: v1
kind: Service
metadata:
    name: api-service
spec:
    selector:
        app: api
    ports:
        - port: 80
          targetPort: 5000
    type: ClusterIP
```

Common Service types include:

- ClusterIP: Exposes a Service within the cluster.
- NodePort: Exposes a Service through a port on cluster nodes.
- LoadBalancer: Requests an external load balancer from
  supported infrastructure.
- ExternalName: Maps a Service to an external DNS name.

ClusterIP is the default Service type.

Services allow applications to communicate without relying
on individual Pod IP addresses.

## Ingress

Ingress defines HTTP and HTTPS routing rules for Services.

An Ingress resource requires an appropriate Ingress
controller to implement those rules.

Ingress can provide:

- Host-based routing.
- Path-based routing.
- TLS termination.

Ingress does not directly expose arbitrary protocols
through its standard HTTP routing rules.

## ConfigMaps and Secrets

ConfigMaps store non-confidential configuration data.

Secrets are intended to store sensitive data such as
passwords and tokens.

Both can be exposed to containers through environment
variables or mounted volumes.

Kubernetes Secret values are commonly represented using
Base64 encoding.

Base64 encoding is not encryption.

Encryption at rest and appropriate RBAC permissions
should be configured for sensitive cluster data.

## Health Probes

Kubernetes supports three main container probes.

### Liveness Probe

Determines whether a container should be restarted.

Repeated liveness probe failures cause the kubelet
to restart the affected container.

### Readiness Probe

Determines whether a container is ready to receive traffic.

A failed readiness probe removes the Pod from normal
Service traffic routing.

Readiness failures do not directly restart containers.

### Startup Probe

Determines whether an application has completed startup.

When configured, startup probes prevent liveness and
readiness probes from running until startup succeeds.

```yaml
livenessProbe:
    httpGet:
        path: /health
        port: 5000
    periodSeconds: 10
    failureThreshold: 3

readinessProbe:
    httpGet:
        path: /ready
        port: 5000
    periodSeconds: 5
```

## Resource Requests and Limits

Resource requests influence Pod scheduling.

Resource limits restrict runtime resource consumption.

```yaml
resources:
    requests:
        cpu: '250m'
        memory: '128Mi'
    limits:
        cpu: '500m'
        memory: '256Mi'
```

1000 millicores represent one CPU core.

CPU limits can cause CPU throttling.

Exceeding a memory limit can cause a container to be
terminated by the operating system's OOM mechanism.

## Jobs and CronJobs

A Job runs Pods until a specified completion condition
is satisfied.

Jobs are suitable for finite workloads such as:

- Database migrations.
- Batch processing.
- Report generation.

```yaml
apiVersion: batch/v1
kind: Job
metadata:
    name: migration
spec:
    backoffLimit: 2
    ttlSecondsAfterFinished: 60
    template:
        spec:
            restartPolicy: Never
            containers:
                - name: migration
                  image: example/migration:1.0.0
```

backoffLimit controls the Job retry limit.

ttlSecondsAfterFinished allows automatic cleanup after
a Job finishes.

CronJobs create Jobs according to a schedule.

Job workloads should be idempotent where possible.

## Persistent Storage

PersistentVolumes represent storage resources available
to the cluster.

PersistentVolumeClaims represent requests for storage.

StorageClasses describe storage provisioning policies.

A StatefulSet is commonly used for workloads requiring
stable network identities and persistent storage.

Deleting a Pod does not necessarily delete its
PersistentVolumeClaim or underlying storage.

Storage lifecycle depends on the workload configuration
and volume reclaim policy.

## Scaling

Horizontal Pod Autoscaler adjusts the number of replicas
based on configured metrics.

CPU utilization-based scaling generally requires CPU
resource requests to be configured.

Vertical scaling changes resource allocations.

Horizontal scaling changes the number of workload instances.

Cluster Autoscaler adjusts the number of nodes in
supported infrastructure environments.

## Security

Kubernetes supports Role-Based Access Control (RBAC).

Roles and ClusterRoles define permissions.

RoleBindings and ClusterRoleBindings grant permissions
to subjects such as users and ServiceAccounts.

NetworkPolicies control supported network traffic between
Pods and other endpoints.

NetworkPolicy enforcement requires a compatible
networking implementation.

Recommended workload security practices include:

- Running containers as non-root users.
- Dropping unnecessary capabilities.
- Disabling privilege escalation.
- Using read-only root filesystems where possible.
- Avoiding unnecessary ServiceAccount token mounts.
- Configuring resource limits.

## Troubleshooting

Common Kubernetes commands include:

```bash
kubectl get pods
kubectl describe pod api-pod
kubectl logs api-pod
kubectl get events
kubectl rollout status deployment/api
kubectl rollout undo deployment/api
```

CrashLoopBackOff indicates repeated container failures
with increasing restart delays.

ImagePullBackOff indicates that Kubernetes is unable
to pull a container image and is retrying with backoff.

Pending Pods may be waiting for scheduling, storage
or other required resources.

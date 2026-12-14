# Redis Documentation

## Introduction

Redis is an in-memory data store commonly used for caching,
session storage, rate limiting, messaging and task queues.

Redis supports multiple data structures and optional
disk persistence.

Redis can provide low-latency access because its working
dataset is primarily stored in memory.

## Data Structures

### Strings

Strings store binary-safe values, including text and numbers.

```bash
SET username naman
GET username
INCR request_count
```

INCR atomically increments an integer value.

### Hashes

Hashes store collections of field-value pairs.

```bash
HSET user:1 name Alice role admin
HGET user:1 name
HGETALL user:1
```

Hashes are useful for representing structured objects.

### Lists

Lists store ordered collections of strings.

```bash
LPUSH tasks task1
RPUSH tasks task2
LPOP tasks
```

Lists can be used to implement simple queues and stacks.

### Sets

Sets contain unique, unordered members.

```bash
SADD tags python docker redis
SISMEMBER tags python
```

### Sorted Sets

Sorted sets contain unique members associated with scores.

```bash
ZADD leaderboard 100 alice
ZADD leaderboard 200 bob
ZREVRANGE leaderboard 0 9 WITHSCORES
```

Sorted sets are useful for leaderboards, scheduling and
ranking systems.

### Streams

Redis Streams store ordered entries with unique IDs.

Streams support consumer groups, pending entries and
message acknowledgment.

They are useful for event processing and messaging systems.

## Expiration

Redis keys can have a time-to-live, or TTL.

```bash
SET session:123 active EX 3600
EXPIRE session:123 1800
TTL session:123
```

EXPIRE sets a key expiration in seconds.

TTL returns the remaining lifetime of a key in seconds.

A TTL result of -1 indicates that the key has no expiration.

A TTL result of -2 indicates that the key does not exist.

Expired keys are removed through passive and active
expiration mechanisms.

## Caching Patterns

### Cache-Aside

In the cache-aside pattern, an application first checks Redis.

On a cache hit, the cached value is returned.

On a cache miss, the application reads from the primary
database and stores the result in Redis.

Cache-aside requires a strategy for invalidating stale data.

### Write-Through

In a write-through caching pattern, writes update the
primary data store and cache as part of the write operation.

### Cache Stampede

A cache stampede occurs when many requests simultaneously
attempt to regenerate an expired or missing cache entry.

Possible mitigation strategies include:

- Request coalescing.
- Distributed locking.
- Randomized expiration times.
- Background cache refresh.

## Eviction Policies

Redis can evict keys when its configured memory limit
is reached.

The maxmemory configuration specifies the memory limit.

Common eviction policies include:

- noeviction: Rejects commands that require additional memory.
- allkeys-lru: Evicts approximately least recently used keys.
- allkeys-lfu: Evicts approximately least frequently used keys.
- volatile-lru: Applies LRU eviction to keys with expiration.
- volatile-ttl: Prefers expiring keys with shorter remaining TTL.

Expiration and eviction are different mechanisms.

Expiration removes keys based on their TTL.

Eviction removes keys to manage memory pressure.

## Persistence

Redis supports two main persistence mechanisms.

### RDB

RDB creates point-in-time snapshots of the dataset.

RDB snapshots are compact and useful for backups.

Changes made after the latest snapshot may be lost
during an unexpected failure.

### AOF

Append-Only File persistence records write operations.

AOF supports different synchronization policies.

The everysec policy typically synchronizes data to disk
approximately once per second.

AOF can reduce the amount of data lost compared with
infrequent RDB snapshots.

Redis can use RDB and AOF together.

## Transactions and Atomicity

MULTI begins a Redis transaction.

EXEC executes the queued commands.

DISCARD cancels the queued transaction.

```bash
MULTI
INCR counter
SET status active
EXEC
```

Redis executes the queued commands without interleaving
commands from other clients.

Redis transactions do not provide SQL-style rollback
for individual command execution errors.

WATCH enables optimistic concurrency control.

If a watched key changes before EXEC, the transaction
is aborted.

Lua scripts can execute multiple Redis operations atomically
with respect to other commands.

## Pub/Sub

Redis Pub/Sub allows publishers to send messages to channels.

```bash
SUBSCRIBE notifications
PUBLISH notifications "New event"
```

Pub/Sub uses at-most-once delivery semantics.

Disconnected subscribers do not receive messages that
were published while they were disconnected.

Redis Streams are more suitable when messages need to be
retained and acknowledged.

## Task Queues

Redis can serve as the storage backend for task queue systems.

BullMQ is a Node.js queue library built on Redis.

BullMQ supports:

- Background jobs.
- Delayed jobs.
- Retry policies.
- Job priorities.
- Worker concurrency.
- Job lifecycle events.

Workers execute jobs independently of HTTP request handlers.

Job handlers should be designed to tolerate duplicate
execution because retries and failures can cause jobs
to be processed more than once.

Redis Pub/Sub alone is not a durable task queue.

## Rate Limiting

Redis is commonly used to implement distributed rate limiting.

A fixed-window rate limiter can use a counter with expiration.

INCR increments the request count.

EXPIRE sets the lifetime of the counter.

Incrementing and setting expiration should be coordinated
atomically when required to avoid leaving counters without TTL.

Other rate-limiting algorithms include sliding windows,
token buckets and leaky buckets.

## Replication and High Availability

Redis supports primary-replica replication.

Replication is asynchronous by default.

Redis Sentinel provides monitoring and automatic failover
for supported Redis deployments.

Redis Cluster partitions data across multiple nodes.

Redis Cluster uses 16384 hash slots.

Replication improves availability but does not guarantee
that every acknowledged write survives a failover.

## Monitoring

Useful Redis commands include:

```bash
PING
INFO
DBSIZE
MEMORY USAGE user:1
SLOWLOG GET 10
```

PING checks server responsiveness.

INFO provides server statistics.

SLOWLOG records commands whose execution exceeds the
configured slow-log threshold.

KEYS can block the server while scanning a large keyspace.

SCAN is generally preferred for incremental key iteration.

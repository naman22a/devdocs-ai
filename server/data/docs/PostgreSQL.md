# PostgreSQL Documentation

## Introduction

PostgreSQL is an open-source relational database management
system that supports SQL, transactions, constraints, indexes
and advanced data types.

PostgreSQL uses Multi-Version Concurrency Control (MVCC)
to manage concurrent database access.

MVCC allows transactions to observe consistent snapshots
of data without requiring ordinary readers and writers
to block each other in many situations.

## Tables and Constraints

Tables organize data into rows and columns.

```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    age INTEGER CHECK (age >= 18),
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

Common constraints include:

- PRIMARY KEY: Uniquely identifies each row.
- UNIQUE: Prevents duplicate values according to uniqueness rules.
- NOT NULL: Prevents null values.
- CHECK: Enforces a specified condition.
- FOREIGN KEY: Enforces referential integrity.

A primary key automatically creates a unique index.

PostgreSQL does not automatically create indexes on the
referencing columns of foreign key constraints.

## Transactions

A transaction groups multiple database operations into
a single logical unit.

Transactions follow ACID properties:

- Atomicity: Operations succeed or fail as a unit.
- Consistency: Database invariants are preserved.
- Isolation: Concurrent transactions are appropriately separated.
- Durability: Committed changes survive failures under
  appropriate durability configuration.

```sql
BEGIN;

UPDATE accounts
SET balance = balance - 500
WHERE id = 1;

UPDATE accounts
SET balance = balance + 500
WHERE id = 2;

COMMIT;
```

ROLLBACK cancels uncommitted changes.

SAVEPOINT allows partial rollback within a transaction.

## Transaction Isolation

PostgreSQL supports the following isolation levels:

- Read Uncommitted
- Read Committed
- Repeatable Read
- Serializable

Read Committed is the default isolation level.

PostgreSQL treats Read Uncommitted as Read Committed.

Under Read Committed, each statement observes a snapshot
of committed data as of the beginning of that statement.

Repeatable Read provides a consistent transaction-level
snapshot.

Serializable provides the strongest isolation level.
Transactions can fail with serialization errors and may
need to be retried.

## Indexes

Indexes improve query performance by providing efficient
access paths to table data.

```sql
CREATE INDEX idx_users_email
ON users(email);
```

PostgreSQL supports several index types:

- B-tree: Equality, range queries and ordered retrieval.
- Hash: Equality comparisons.
- GIN: Inverted indexes, useful for arrays, JSONB and full-text search.
- GiST: Extensible indexing, including spatial use cases.
- BRIN: Compact indexes useful for large, physically correlated tables.

B-tree is the default index type.

Indexes consume storage and introduce overhead for
insert, update and delete operations.

A composite index contains multiple columns.

```sql
CREATE INDEX idx_submissions_user_created
ON submissions(user_id, created_at);
```

Column order influences how effectively a composite
B-tree index can support different queries.

## Query Execution Plans

EXPLAIN displays the execution plan selected by PostgreSQL.

```sql
EXPLAIN SELECT * FROM users WHERE id = 10;
```

EXPLAIN ANALYZE executes the statement and reports actual
execution statistics.

```sql
EXPLAIN ANALYZE
SELECT * FROM users WHERE id = 10;
```

EXPLAIN ANALYZE should be used carefully with statements
that modify data because those statements are executed.

Common execution plan operations include:

- Sequential Scan
- Index Scan
- Bitmap Heap Scan
- Nested Loop
- Hash Join
- Merge Join

A sequential scan is not always inefficient. It may be
appropriate when a query reads a large portion of a table.

## Joins

Joins combine rows from multiple tables.

INNER JOIN returns rows satisfying the join condition.

LEFT JOIN returns all rows from the left table and matching
rows from the right table.

Unmatched right-side columns are returned as NULL.

```sql
SELECT users.name, submissions.status
FROM users
LEFT JOIN submissions
ON users.id = submissions.user_id;
```

CROSS JOIN produces the Cartesian product of two tables.

## JSONB

PostgreSQL supports JSON and JSONB data types.

JSON stores the original JSON text.

JSONB stores a decomposed binary representation that
supports efficient processing and indexing.

```sql
CREATE TABLE events (
    id BIGSERIAL PRIMARY KEY,
    metadata JSONB NOT NULL
);

CREATE INDEX idx_events_metadata
ON events USING GIN(metadata);
```

JSONB is useful for flexible metadata but should not
automatically replace normalized relational schemas.

## Connection Pooling

Opening database connections consumes resources.

Connection pooling allows applications to reuse existing
database connections.

PgBouncer is an external connection pooler for PostgreSQL.

The maximum number of database connections is controlled
by the max_connections configuration parameter.

Increasing max_connections without considering memory
and workload requirements can reduce performance.

## Vacuum and Maintenance

Updates and deletes can leave obsolete row versions
because PostgreSQL uses MVCC.

VACUUM makes space occupied by obsolete row versions
available for reuse.

Autovacuum performs automatic vacuuming and analysis.

ANALYZE collects table statistics used by the query planner.

VACUUM FULL rewrites a table and can return unused space
to the operating system, but requires an exclusive table lock.

## Backup and Recovery

pg_dump creates logical database backups.

```bash
pg_dump -U postgres -Fc mydatabase > backup.dump
```

pg_restore restores supported archive-format backups.

Write-Ahead Logging (WAL) records database changes before
the corresponding data pages are written to disk.

WAL supports crash recovery, replication and point-in-time
recovery when combined with appropriate backups and archiving.

Replication is not a replacement for backups because
accidental deletions can also be replicated.

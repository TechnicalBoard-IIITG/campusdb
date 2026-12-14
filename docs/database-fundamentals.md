# Database fundamentals

## Why not a JSON file?

A file works for one program and a little data. A database server adds what real apps need:

- **Many users at once** without overwriting each other's changes.
- **Rules** that keep the data correct, whatever program writes it.
- **Queries**: ask a question and get only the rows you need, fast, even with millions of rows.
- **Durability**: a saved change survives a crash or a power cut.

## The relational model

Data lives in **tables**. A table has **columns** (with a type) and **rows**.

```
projects
 id | name             | category        | status      | owner_id
----+------------------+-----------------+-------------+---------
  1 | Campus Navigator | Web Development | In Progress |        4
  2 | Tiny Shell       | Systems         | Completed   |     NULL
```

- **Primary key** (`id`): identifies one row. Unique and never NULL.
- **Foreign key** (`owner_id`): points to the primary key of another table (`students.id`).
- **NULL**: "no value". It is not zero and not an empty string. `NULL = NULL` is not true;
  use `IS NULL`.

## SQL in four verbs

| Verb | Does | CRUD |
|---|---|---|
| `INSERT` | adds rows | Create |
| `SELECT` | reads rows | Read |
| `UPDATE` | changes rows | Update |
| `DELETE` | removes rows | Delete |

Plus `CREATE TABLE` and `ALTER TABLE` to change the structure. See the [SQL cheat sheet](sql-cheatsheet.md).

## Constraints

Constraints are rules the database checks on every write:
`NOT NULL`, `UNIQUE`, `CHECK`, `PRIMARY KEY`, `FOREIGN KEY`, `DEFAULT`.
The API validates input too, but the database is the last line of defence: scripts, other apps and
your own bugs all go through it.

## Transactions and ACID

A transaction groups statements so they succeed or fail as one.

| Letter | Means | Example |
|---|---|---|
| **A**tomicity | all or nothing | student and first project are saved together (E14) |
| **C**onsistency | constraints hold after every transaction | no project points to a missing student |
| **I**solation | concurrent transactions do not see each other's half-done work | two people editing at once |
| **D**urability | committed data survives a crash | power cut after "saved" |

## Indexes

An index is a sorted copy of one or more columns with pointers to the rows, like the index of a book.
It makes lookups fast and writes a little slower. `EXPLAIN ANALYZE` shows whether a query uses one (E15).

## Normalization in one paragraph

Store each fact once. If a student's name were copied into every project row, renaming the student would
mean updating many rows, and a missed row would make the data disagree with itself. So `projects` stores
`owner_id` and the name lives only in `students`; a `JOIN` puts them together when you read.

## SQL injection

Never paste user input into SQL text. Send it as a parameter:

```python
# Wrong: the input becomes SQL
cursor.execute(f"SELECT * FROM projects WHERE name = '{name}'")
# Right: the input stays a value
cursor.execute("SELECT * FROM projects WHERE name = %s", (name,))
```

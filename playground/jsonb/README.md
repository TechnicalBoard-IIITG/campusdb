# JSONB: documents inside PostgreSQL

A JSONB column stores JSON in a binary form that PostgreSQL can search and index.
It gives you some of the flexibility of a document database without leaving SQL.

**Good use:** fields that vary from row to row, such as project metadata (technologies,
links, tags), settings, or data from an outside API.
**Poor use:** fields that every row has and that you filter or join on all the time.
Keep those as normal columns, with types and constraints.

Operators you will use:

| Operator | Meaning | Example |
|---|---|---|
| `->` | get a field as JSON | `metadata -> 'technologies'` |
| `->>` | get a field as text | `metadata ->> 'github'` |
| `?` | does the array or object contain this text? | `metadata -> 'technologies' ? 'Python'` |
| `@>` | does the left JSON contain the right JSON? | `metadata @> '{"tags": ["team"]}'` |

Run the demo (it only reads):

```
docker compose exec postgres psql -U campus_app -d campusdb -f /playground/jsonb/demo.sql
```

# MongoDB: document database

MongoDB keeps **documents** (stored as BSON, a binary form of JSON) in **collections**.
A document can hold nested objects and arrays, so one read can return a whole record:
a student with their skills and projects inside.

**Use it for:** records that vary in shape and are usually read whole: catalogs, content,
user profiles, event data.
**Think twice when:** the data has many relationships and rules that must always hold,
such as money moving between accounts. MongoDB has transactions and schema validation,
but in a relational database these are the default.

The container's init script creates a `campus` database with a `students` collection,
a validator (a schema rule) and five documents.

## Try it

```
docker compose up -d mongodb
uv run --group playground python playground/mongodb/demo.py
```

Or open the Mongo shell (it asks for MONGO_PASSWORD from .env):

```
docker compose exec mongodb mongosh -u admin -p --authenticationDatabase admin campus
```

In mongosh:

```
db.students.find()
db.students.find({ skills: "Python" })
db.students.find({ year: { $gte: 3 } }, { name: 1, _id: 0 })
db.students.insertOne({ name: "Test", branch: "CSE", year: "two" })   // the validator refuses this. Why?
```

## Questions to answer

1. How would you store "Asha owns Campus Navigator" here? Inside the student document,
   or in a separate projects collection? What changes when a project has three owners?
2. The insert with `year: "two"` fails. Which part of `infrastructure/mongodb/init/01-campus.js` refuses it?

"""MongoDB demo: documents, nested arrays, queries and an aggregation.

    docker compose up -d mongodb
    uv run --group playground python playground/mongodb/demo.py

It works in its own collection, demo_projects, which it creates again on every run.
"""

import sys
from pathlib import Path
from pprint import pprint

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _settings import need, settings  # noqa: E402
from pymongo import MongoClient  # noqa: E402
from pymongo.errors import PyMongoError  # noqa: E402


def main() -> None:
    client = MongoClient(
        host="127.0.0.1",
        port=settings.mongo_port,
        username=settings.mongo_user,
        password=need(settings.mongo_password, "MONGO_PASSWORD"),
        authSource="admin",
        serverSelectionTimeoutMS=3000,
    )
    db = client["campus"]

    print("1. Students created by the init script")
    for student in db.students.find({}, {"_id": 0, "name": 1, "branch": 1, "skills": 1}):
        print("  ", student)

    print("\n2. Students who know Python (a query on an array field)")
    for student in db.students.find({"skills": "Python"}, {"_id": 0, "name": 1}):
        print("  ", student["name"])

    print("\n3. A collection of projects with nested documents")
    db.demo_projects.drop()
    db.demo_projects.insert_many(
        [
            {
                "name": "Campus Navigator",
                "status": "In Progress",
                "team": [
                    {"name": "Asha Rao", "role": "backend"},
                    {"name": "Chen Wei", "role": "frontend"},
                ],
                "technologies": ["FastAPI", "PostgreSQL", "React"],
            },
            {
                "name": "Crop Disease Classifier",
                "status": "Completed",
                "team": [{"name": "Divya Menon", "role": "ml"}],
                "technologies": ["Python", "PyTorch"],
                "dataset": {"images": 5400, "classes": 12},
            },
            {
                "name": "Smart Dustbin",
                "status": "Planned",
                "team": [{"name": "Ben Thomas", "role": "hardware"}],
                "technologies": ["Arduino"],
            },
        ]
    )
    print("   Note: only one project has a 'dataset' field. No ALTER TABLE was needed.")
    pprint(db.demo_projects.find_one({"name": "Crop Disease Classifier"}, {"_id": 0}))

    print("\n4. Update inside an array: add a member to one team")
    db.demo_projects.update_one(
        {"name": "Smart Dustbin"}, {"$push": {"team": {"name": "Asha Rao", "role": "firmware"}}}
    )
    print("  ", db.demo_projects.find_one({"name": "Smart Dustbin"}, {"_id": 0, "team": 1}))

    print("\n5. Aggregation: how many projects is each person in?")
    pipeline = [
        {"$unwind": "$team"},
        {"$group": {"_id": "$team.name", "projects": {"$sum": 1}}},
        {"$sort": {"projects": -1, "_id": 1}},
    ]
    for row in db.demo_projects.aggregate(pipeline):
        print(f"   {row['_id']}: {row['projects']}")
    print(
        "\n   The same question in SQL needs a join table: compare with playground/postgres/demo.sql"
    )


if __name__ == "__main__":
    try:
        main()
    except PyMongoError as error:
        raise SystemExit(
            f"MongoDB error: {error}\nIs it running? docker compose up -d mongodb"
        ) from None

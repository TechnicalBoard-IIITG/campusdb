"""Qdrant demo: store small vectors and search for the nearest ones.

    docker compose up -d qdrant
    uv run --group playground python playground/qdrant/demo.py

The vectors are hand-made, with three numbers: how much a project is about
[software, hardware, data]. A real system gets vectors from an embedding model.
"""

import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _settings import need, settings  # noqa: E402
from qdrant_client import QdrantClient  # noqa: E402
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    VectorParams,
)  # noqa: E402

# The API key travels over plain HTTP here. That is fine for 127.0.0.1 on your own laptop only.
warnings.filterwarnings("ignore", message=".*insecure connection.*")

COLLECTION = "demo_projects"
PROJECTS = [
    ("Campus Navigator", "Web Development", [0.9, 0.1, 0.3]),
    ("Crop Disease Classifier", "Machine Learning", [0.6, 0.0, 0.9]),
    ("Air Quality Forecaster", "Machine Learning", [0.5, 0.2, 0.9]),
    ("Smart Dustbin", "Other", [0.2, 0.9, 0.1]),
    ("Weather Station", "Other", [0.3, 0.8, 0.6]),
    ("Tiny Shell", "Systems", [0.9, 0.2, 0.0]),
    ("Log Anomaly Detector", "Cybersecurity", [0.7, 0.0, 0.7]),
]


def show(title: str, points) -> None:
    print(title)
    for point in points:
        print(f"   {point.score:.3f}  {point.payload['name']} ({point.payload['category']})")
    print()


def main() -> None:
    client = QdrantClient(
        host="127.0.0.1",
        port=settings.qdrant_port,
        api_key=need(settings.qdrant_api_key, "QDRANT_API_KEY"),
        https=False,
        timeout=5,
    )
    if client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    client.create_collection(
        COLLECTION, vectors_config=VectorParams(size=3, distance=Distance.COSINE)
    )
    client.upsert(
        COLLECTION,
        points=[
            PointStruct(id=i, vector=vector, payload={"name": name, "category": category})
            for i, (name, category, vector) in enumerate(PROJECTS, start=1)
        ],
        wait=True,
    )
    print(f"Stored {len(PROJECTS)} projects as 3-number vectors [software, hardware, data]\n")

    query = [0.6, 0.0, 0.8]
    show(
        f"1. Nearest to a data-heavy software project {query}",
        client.query_points(COLLECTION, query=query, limit=3).points,
    )

    query = [0.1, 1.0, 0.2]
    show(
        f"2. Nearest to a hardware project {query}",
        client.query_points(COLLECTION, query=query, limit=3).points,
    )

    only_ml = Filter(
        must=[FieldCondition(key="category", match=MatchValue(value="Machine Learning"))]
    )
    show(
        "3. Same as 1, but only Machine Learning projects (vector search plus a payload filter)",
        client.query_points(
            COLLECTION, query=[0.6, 0.0, 0.8], query_filter=only_ml, limit=3
        ).points,
    )

    print("Note: a vector search always returns the nearest points, even if none is a good match.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # noqa: BLE001
        raise SystemExit(
            f"Qdrant error: {error}\nIs it running? docker compose up -d qdrant"
        ) from None

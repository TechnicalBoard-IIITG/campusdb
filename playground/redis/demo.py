"""Redis demo: strings with expiry, counters, hashes, lists and a simple cache.

    docker compose up -d redis
    uv run --group playground python playground/redis/demo.py

Every key it writes starts with "demo:".
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _settings import need, settings  # noqa: E402
from redis import Redis  # noqa: E402
from redis.exceptions import RedisError  # noqa: E402


def slow_count_of_projects() -> str:
    time.sleep(1)  # stands in for a slow database query
    return "100"


def main() -> None:
    r = Redis(
        host="127.0.0.1",
        port=settings.redis_port,
        password=need(settings.redis_password, "REDIS_PASSWORD"),
        decode_responses=True,
        socket_timeout=3,
    )
    r.ping()

    print("1. A session key that expires after 30 seconds")
    r.set("demo:session:abc123", "asha", ex=30)
    print(f"   value={r.get('demo:session:abc123')!r}  seconds left={r.ttl('demo:session:abc123')}")

    print("\n2. A counter: INCR is atomic, so two clients never lose an update")
    r.delete("demo:project:7:views")
    for _ in range(5):
        r.incr("demo:project:7:views")
    print(f"   views={r.get('demo:project:7:views')}")

    print("\n3. A hash: a small object under one key")
    r.hset("demo:project:7", mapping={"name": "Campus Navigator", "status": "In Progress"})
    print(f"   {r.hgetall('demo:project:7')}")

    print("\n4. A list as a queue of jobs")
    r.delete("demo:jobs")
    r.rpush("demo:jobs", "send-email:12", "resize-image:7", "build-report:3")
    print(f"   next job: {r.lpop('demo:jobs')}, still waiting: {r.lrange('demo:jobs', 0, -1)}")

    print("\n5. Cache-aside: ask Redis first, and the slow source only on a miss")
    r.delete("demo:cache:project_count")
    for attempt in (1, 2):
        start = time.perf_counter()
        value = r.get("demo:cache:project_count")
        source = "cache"
        if value is None:
            value = slow_count_of_projects()
            r.set("demo:cache:project_count", value, ex=60)
            source = "slow query"
        print(
            f"   try {attempt}: {value} from {source} in {1000 * (time.perf_counter() - start):.1f} ms"
        )


if __name__ == "__main__":
    try:
        main()
    except RedisError as error:
        raise SystemExit(
            f"Redis error: {error}\nIs it running? docker compose up -d redis"
        ) from None

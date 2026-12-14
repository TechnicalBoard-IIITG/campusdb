# Redis: key-value store

Redis keeps **keys** that point to **values**, in memory, so reads and writes take well under
a millisecond. Values can be strings, counters, hashes (small objects), lists and sets.
A key can expire by itself after a number of seconds.

**Use it for:** caches, login sessions, counters, rate limits, queues of small jobs,
short-lived codes.
**Think twice when:** you need to search by anything other than the key, or the data must never
be lost. Redis can save to disk (this setup uses `--appendonly yes`), but it is usually
a fast copy next to a main database, not the main database itself.

## Try it

```
docker compose up -d redis
uv run --group playground python playground/redis/demo.py
```

Or open redis-cli (the container logs in for you):

```
docker compose exec redis redis-cli
SET greeting "hello" EX 30
TTL greeting
INCR visits
HSET student:1 name "Asha" branch "CSE"
HGETALL student:1
KEYS *          (fine for practice; never on a big production server)
```

## Questions to answer

1. The app counts how often each project page is opened. Why is `INCR` safer than
   "read the number, add 1, write it back" when two users click at the same time?
2. You cache the result of `/api/analytics` for 60 seconds. What is the risk, and what is the gain?

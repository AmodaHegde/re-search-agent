import json
import time
from pathlib import Path

import aiosqlite

DB_PATH = Path("cache.db")
DEFAULT_TTL_SECONDS = 7 * 24 * 60 * 60  # 7 days


def _normalize(text: str) -> str:
    return text.strip().lower()


async def init_cache_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA journal_mode = WAL;")
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS dossier_cache (
                lookup_key TEXT PRIMARY KEY,
                domain TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )
        await db.commit()


async def get_cached_dossier(
    query: str, ttl_seconds: int = DEFAULT_TTL_SECONDS
) -> dict | None:
    key = _normalize(query)
    cutoff = time.time() - ttl_seconds

    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            """
            SELECT payload FROM dossier_cache
            WHERE (lookup_key = ? OR domain = ?) AND created_at > ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (key, key, cutoff),
        ) as cursor:
            row = await cursor.fetchone()
            return json.loads(row[0]) if row else None


async def save_cached_dossier(query: str, domain: str, dossier_dict: dict) -> None:
    now = time.time()
    payload = json.dumps(dossier_dict)
    norm_query = _normalize(query)
    norm_domain = _normalize(domain)

    async with aiosqlite.connect(DB_PATH) as db:
        # Store under both the raw query and canonical domain
        for key in {norm_query, norm_domain}:
            await db.execute(
                """
                INSERT OR REPLACE INTO dossier_cache (lookup_key, domain, payload, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (key, norm_domain, payload, now),
            )
        await db.commit()
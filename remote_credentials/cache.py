import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

from .models import CacheSettings


def _utcnow_ts() -> float:
    return datetime.now(timezone.utc).timestamp()


class TokenCache:
    """
    Token cache in SQLite (singleton).
    Schema: tokens(key TEXT PK, access_token TEXT, exp REAL NULL)
    exp=NULL indicates static token (no expiration).

    Configuration via environment variables:
        TOKEN_CACHE_DB: Path to SQLite database file or ':memory:' (default)
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
                    cls._instance._init_db()
        return cls._instance

    def _init_db(self) -> None:
        settings = CacheSettings()
        db_path = settings.db

        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._db_lock = threading.Lock()

        with self._db_lock:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tokens (
                    key TEXT PRIMARY KEY,
                    access_token TEXT NOT NULL,
                    exp REAL
                )
                """
            )
            self._conn.commit()

    def get(self, key: str, skew: float = 60.0) -> tuple[str, float | None] | None:
        """
        Returns (access_token, exp) if valid, None otherwise.
        For tokens with expiration, considers the skew.
        """
        now = _utcnow_ts()
        with self._db_lock:
            row = self._conn.execute(
                "SELECT access_token, exp FROM tokens WHERE key = ?",
                (key,),
            ).fetchone()

        if not row:
            return None

        token, exp = row
        if exp is not None and exp <= now + skew:
            return None

        return (token, exp)

    def set(self, key: str, access_token: str, exp: float | None = None) -> None:
        """Stores token. exp=None for static tokens."""
        with self._db_lock:
            self._conn.execute(
                "REPLACE INTO tokens (key, access_token, exp) VALUES (?, ?, ?)",
                (key, access_token, exp),
            )
            self._conn.commit()

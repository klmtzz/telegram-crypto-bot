"""SQLite database operations"""

import sqlite3
from contextlib import contextmanager
from typing import List


class Database:
    """Simple SQLite database for user favorites."""

    def __init__(self, db_path: str = "crypto_bot.db"):
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_db(self):
        """Initialize database schema."""
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    coin_symbol TEXT NOT NULL,
                    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id, coin_symbol)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS price_alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    coin_symbol TEXT NOT NULL,
                    target_price REAL NOT NULL,
                    condition TEXT NOT NULL,  -- 'above' or 'below'
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
                """
            )

    def add_favorite(self, user_id: int, coin_symbol: str) -> bool:
        """Add coin to user's favorites."""
        try:
            with self._connect() as conn:
                conn.execute(
                    "INSERT OR IGNORE INTO favorites (user_id, coin_symbol) VALUES (?, ?)",
                    (user_id, coin_symbol),
                )
                return conn.total_changes > 0
        except sqlite3.Error:
            return False

    def remove_favorite(self, user_id: int, coin_symbol: str) -> bool:
        """Remove coin from user's favorites."""
        try:
            with self._connect() as conn:
                conn.execute(
                    "DELETE FROM favorites WHERE user_id = ? AND coin_symbol = ?",
                    (user_id, coin_symbol),
                )
                return conn.total_changes > 0
        except sqlite3.Error:
            return False

    def get_favorites(self, user_id: int) -> List[str]:
        """Get user's favorite coins."""
        try:
            with self._connect() as conn:
                cursor = conn.execute(
                    "SELECT coin_symbol FROM favorites WHERE user_id = ? ORDER BY added_at DESC",
                    (user_id,),
                )
                return [row[0] for row in cursor.fetchall()]
        except sqlite3.Error:
            return []

    def add_alert(self, user_id: int, coin_symbol: str, target_price: float, condition: str) -> bool:
        """Add price alert."""
        try:
            with self._connect() as conn:
                conn.execute(
                    """INSERT INTO price_alerts 
                       (user_id, coin_symbol, target_price, condition) 
                       VALUES (?, ?, ?, ?)""",
                    (user_id, coin_symbol, target_price, condition),
                )
                return True
        except sqlite3.Error:
            return False

    def get_active_alerts(self) -> List[dict]:
        """Get all active price alerts."""
        try:
            with self._connect() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(
                    """SELECT * FROM price_alerts 
                       WHERE is_active = 1 
                       ORDER BY created_at DESC"""
                )
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error:
            return []

"""
SQLite Database Manager — handles all connections, queries, and CRUD operations.
"""

import sqlite3
import json
import hashlib
import os
from datetime import datetime
from database.models import TABLES, DEFAULT_SETTINGS


DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "password_analyzer.db")


class DatabaseManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.db_path = DB_PATH
        self._init_db()

    def _get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_conn() as conn:
            for table_sql in TABLES.values():
                conn.execute(table_sql)
            # Insert default settings
            for key, value in DEFAULT_SETTINGS.items():
                conn.execute(
                    "INSERT OR IGNORE INTO app_settings (key, value) VALUES (?, ?)",
                    (key, value)
                )
            conn.commit()

    # ── Settings ──────────────────────────────────────────────────────────────
    def get_setting(self, key: str, default=None):
        with self._get_conn() as conn:
            row = conn.execute("SELECT value FROM app_settings WHERE key=?", (key,)).fetchone()
            return row["value"] if row else default

    def set_setting(self, key: str, value: str):
        with self._get_conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO app_settings (key, value, updated_at) VALUES (?, ?, ?)",
                (key, value, datetime.now().isoformat())
            )
            conn.commit()

    # ── Analysis History ───────────────────────────────────────────────────────
    def save_analysis(self, data: dict) -> int:
        with self._get_conn() as conn:
            cursor = conn.execute("""
                INSERT INTO analysis_history (
                    password_hash, password_masked, strength_score, risk_level,
                    entropy_bits, crack_time_display, length,
                    has_uppercase, has_lowercase, has_numbers, has_special,
                    has_repeated, has_sequential, has_keyboard_pattern, is_common,
                    complexity_index, recommendations
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, (
                data.get("password_hash", ""),
                data.get("password_masked", ""),
                data.get("strength_score", 0),
                data.get("risk_level", "Unknown"),
                data.get("entropy_bits", 0.0),
                data.get("crack_time_display", "Unknown"),
                data.get("length", 0),
                int(data.get("has_uppercase", False)),
                int(data.get("has_lowercase", False)),
                int(data.get("has_numbers", False)),
                int(data.get("has_special", False)),
                int(data.get("has_repeated", False)),
                int(data.get("has_sequential", False)),
                int(data.get("has_keyboard_pattern", False)),
                int(data.get("is_common", False)),
                data.get("complexity_index", 0.0),
                json.dumps(data.get("recommendations", []))
            ))
            conn.commit()
            return cursor.lastrowid

    def get_analysis_history(self, limit: int = 100):
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM analysis_history ORDER BY analyzed_at DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_total_analyzed(self) -> int:
        with self._get_conn() as conn:
            return conn.execute("SELECT COUNT(*) as c FROM analysis_history").fetchone()["c"]

    def get_weak_count(self) -> int:
        with self._get_conn() as conn:
            return conn.execute(
                "SELECT COUNT(*) as c FROM analysis_history WHERE risk_level IN ('Critical','High')"
            ).fetchone()["c"]

    def get_average_score(self) -> float:
        with self._get_conn() as conn:
            row = conn.execute("SELECT AVG(strength_score) as avg FROM analysis_history").fetchone()
            return round(row["avg"] or 0, 1)

    def get_average_entropy(self) -> float:
        with self._get_conn() as conn:
            row = conn.execute("SELECT AVG(entropy_bits) as avg FROM analysis_history").fetchone()
            return round(row["avg"] or 0, 1)

    def get_risk_distribution(self) -> dict:
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT risk_level, COUNT(*) as cnt FROM analysis_history GROUP BY risk_level"
            ).fetchall()
            return {r["risk_level"]: r["cnt"] for r in rows}

    def get_score_distribution(self) -> list:
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT strength_score FROM analysis_history ORDER BY analyzed_at DESC LIMIT 200"
            ).fetchall()
            return [r["strength_score"] for r in rows]

    def get_entropy_distribution(self) -> list:
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT entropy_bits FROM analysis_history ORDER BY analyzed_at DESC LIMIT 200"
            ).fetchall()
            return [r["entropy_bits"] for r in rows]

    def get_trend_data(self, limit: int = 30) -> list:
        with self._get_conn() as conn:
            rows = conn.execute("""
                SELECT strength_score, analyzed_at
                FROM analysis_history
                ORDER BY analyzed_at DESC LIMIT ?
            """, (limit,)).fetchall()
            return [dict(r) for r in reversed(rows)]

    def get_char_usage(self) -> dict:
        with self._get_conn() as conn:
            row = conn.execute("""
                SELECT
                    SUM(has_uppercase) as upper,
                    SUM(has_lowercase) as lower,
                    SUM(has_numbers) as numbers,
                    SUM(has_special) as special
                FROM analysis_history
            """).fetchone()
            return dict(row) if row else {}

    # ── Generated Passwords ────────────────────────────────────────────────────
    def save_generated_password(self, data: dict) -> int:
        with self._get_conn() as conn:
            cursor = conn.execute("""
                INSERT INTO generated_passwords (password_hash, password_masked, tier, length, strength_score)
                VALUES (?,?,?,?,?)
            """, (
                data.get("password_hash", ""),
                data.get("password_masked", ""),
                data.get("tier", "Medium"),
                data.get("length", 12),
                data.get("strength_score", 0)
            ))
            conn.commit()
            return cursor.lastrowid

    # ── Wordlist Sessions ──────────────────────────────────────────────────────
    def save_wordlist_session(self, data: dict) -> int:
        with self._get_conn() as conn:
            cursor = conn.execute("""
                INSERT INTO wordlist_sessions (session_name, input_data, total_generated, export_path)
                VALUES (?,?,?,?)
            """, (
                data.get("session_name", "Unnamed"),
                json.dumps(data.get("input_data", {})),
                data.get("total_generated", 0),
                data.get("export_path", None)
            ))
            conn.commit()
            return cursor.lastrowid

    def get_wordlist_sessions(self, limit: int = 50):
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM wordlist_sessions ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    # ── Reports ────────────────────────────────────────────────────────────────
    def save_report(self, data: dict) -> int:
        with self._get_conn() as conn:
            cursor = conn.execute("""
                INSERT INTO security_reports (report_title, report_type, pdf_path, analysis_ids)
                VALUES (?,?,?,?)
            """, (
                data.get("report_title", "Security Report"),
                data.get("report_type", "Full"),
                data.get("pdf_path", None),
                json.dumps(data.get("analysis_ids", []))
            ))
            conn.commit()
            return cursor.lastrowid

    def get_reports(self, limit: int = 50):
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM security_reports ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    # ── Utilities ──────────────────────────────────────────────────────────────
    @staticmethod
    def hash_password(password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def mask_password(password: str) -> str:
        if len(password) <= 2:
            return "*" * len(password)
        return password[0] + "*" * (len(password) - 2) + password[-1]

    def clear_history(self):
        with self._get_conn() as conn:
            conn.execute("DELETE FROM analysis_history")
            conn.commit()

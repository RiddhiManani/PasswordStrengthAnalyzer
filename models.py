"""
Database table schemas and data models.
"""

TABLES = {
    "analysis_history": """
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            password_hash TEXT NOT NULL,
            password_masked TEXT NOT NULL,
            strength_score INTEGER NOT NULL DEFAULT 0,
            risk_level TEXT NOT NULL DEFAULT 'Unknown',
            entropy_bits REAL NOT NULL DEFAULT 0.0,
            crack_time_display TEXT NOT NULL DEFAULT 'Unknown',
            length INTEGER NOT NULL DEFAULT 0,
            has_uppercase BOOLEAN NOT NULL DEFAULT 0,
            has_lowercase BOOLEAN NOT NULL DEFAULT 0,
            has_numbers BOOLEAN NOT NULL DEFAULT 0,
            has_special BOOLEAN NOT NULL DEFAULT 0,
            has_repeated BOOLEAN NOT NULL DEFAULT 0,
            has_sequential BOOLEAN NOT NULL DEFAULT 0,
            has_keyboard_pattern BOOLEAN NOT NULL DEFAULT 0,
            is_common BOOLEAN NOT NULL DEFAULT 0,
            complexity_index REAL NOT NULL DEFAULT 0.0,
            recommendations TEXT NOT NULL DEFAULT '[]',
            analyzed_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """,
    "generated_passwords": """
        CREATE TABLE IF NOT EXISTS generated_passwords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            password_hash TEXT NOT NULL,
            password_masked TEXT NOT NULL,
            tier TEXT NOT NULL DEFAULT 'Medium',
            length INTEGER NOT NULL DEFAULT 12,
            strength_score INTEGER NOT NULL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """,
    "wordlist_sessions": """
        CREATE TABLE IF NOT EXISTS wordlist_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_name TEXT NOT NULL,
            input_data TEXT NOT NULL DEFAULT '{}',
            total_generated INTEGER NOT NULL DEFAULT 0,
            export_path TEXT DEFAULT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """,
    "security_reports": """
        CREATE TABLE IF NOT EXISTS security_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_title TEXT NOT NULL,
            report_type TEXT NOT NULL DEFAULT 'Full',
            pdf_path TEXT DEFAULT NULL,
            analysis_ids TEXT NOT NULL DEFAULT '[]',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """,
    "app_settings": """
        CREATE TABLE IF NOT EXISTS app_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """
}

DEFAULT_SETTINGS = {
    "theme": "dark",
    "default_password_length": "16",
    "auto_analyze": "true",
    "show_password": "false",
    "export_format": "pdf",
    "max_history": "1000"
}

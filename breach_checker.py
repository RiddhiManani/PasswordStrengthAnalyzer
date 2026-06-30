"""
Offline breach checker — checks passwords against common password lists.
"""

import os
import hashlib

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
COMMON_PASSWORDS_FILE = os.path.join(DATA_DIR, "common_passwords.txt")


class BreachChecker:
    _instance = None
    _common_passwords: set = set()
    _loaded = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._loaded:
            self._load_common_passwords()
            BreachChecker._loaded = True

    def _load_common_passwords(self):
        """Load common password list into memory set for O(1) lookup."""
        if os.path.exists(COMMON_PASSWORDS_FILE):
            with open(COMMON_PASSWORDS_FILE, "r", encoding="utf-8", errors="ignore") as f:
                BreachChecker._common_passwords = {
                    line.strip().lower() for line in f if line.strip()
                }

    def is_common_password(self, password: str) -> bool:
        """Check if the password is in the common list (case-insensitive)."""
        return password.lower() in self._common_passwords

    def check_weak_patterns(self, password: str) -> list:
        """Return a list of detected weak pattern descriptions."""
        issues = []
        p = password.lower()

        weak_patterns = [
            ("password", "Contains the word 'password'"),
            ("123456", "Contains '123456' sequence"),
            ("qwerty", "Contains 'qwerty' keyboard pattern"),
            ("abc123", "Contains 'abc123' pattern"),
            ("letmein", "Contains 'letmein'"),
            ("admin", "Contains 'admin'"),
            ("welcome", "Contains 'welcome'"),
            ("monkey", "Contains 'monkey'"),
            ("dragon", "Contains 'dragon'"),
            ("master", "Contains 'master'"),
            ("sunshine", "Contains 'sunshine'"),
            ("princess", "Contains 'princess'"),
        ]

        for pattern, message in weak_patterns:
            if pattern in p:
                issues.append(message)

        return issues

    def get_breach_score_penalty(self, password: str) -> int:
        """Return a score penalty (0–40) based on breach findings."""
        if self.is_common_password(password):
            return 40
        issues = self.check_weak_patterns(password)
        return min(len(issues) * 8, 30)

    @property
    def total_loaded(self) -> int:
        return len(self._common_passwords)

"""
PassGuard — Password Strength Analyzer & Security Intelligence Dashboard
Entry point.
"""
import sys
import os

# Ensure project root is on the path so all imports resolve
sys.path.insert(0, os.path.dirname(__file__))

def main():
    # Initialise database first
    from database.db_manager import DatabaseManager
    DatabaseManager()

    # Seed demo data if the DB is fresh
    _seed_demo_data()

    # Launch GUI
    from ui.app import App
    app = App()
    app.mainloop()


def _seed_demo_data():
    """Insert a handful of sample analyses so charts are populated on first run."""
    from database.db_manager import DatabaseManager
    from core.analyzer import analyze_password

    db = DatabaseManager()
    if db.get_total_analyzed() > 0:
        return  # Already has data

    sample_passwords = [
        "password", "123456", "qwerty123", "abc123",
        "Summer2023!", "MyD0g!sC00l#", "P@ssw0rd99",
        "Tr0ub4dor&3_xK9mP!", "correct-horse-battery-staple",
        "hunter2", "iloveyou", "admin123", "letmein!",
        "Xk9#mP!qL2@nR8$vT", "Z!3kQ#9mW@5pN$7rY&2sA",
        "dragon", "sunshine", "monkey123",
        "C0mpl3x!P@ss#2024$", "Ultra$3cur3!P@ssw0rd#99",
    ]

    for pw in sample_passwords:
        try:
            result = analyze_password(pw)
            db.save_analysis(result)
        except Exception as e:
            print(f"Seed error for '{pw[:8]}...': {e}")


if __name__ == "__main__":
    main()

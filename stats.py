"""
Statistical computation layer — aggregates DB data for charts and dashboard.
"""

from database.db_manager import DatabaseManager


def get_dashboard_stats() -> dict:
    db = DatabaseManager()
    return {
        "total_analyzed":  db.get_total_analyzed(),
        "weak_count":      db.get_weak_count(),
        "average_score":   db.get_average_score(),
        "average_entropy": db.get_average_entropy(),
        "risk_distribution": db.get_risk_distribution(),
    }


def get_chart_data() -> dict:
    db = DatabaseManager()
    return {
        "score_distribution":   db.get_score_distribution(),
        "entropy_distribution": db.get_entropy_distribution(),
        "risk_distribution":    db.get_risk_distribution(),
        "char_usage":           db.get_char_usage(),
        "trend_data":           db.get_trend_data(30),
    }

"""
Entropy calculator — Shannon entropy, crack time estimation, complexity rating.
"""

import math
import re
from core.patterns import get_charset_size


def calculate_entropy(password: str) -> float:
    """Calculate Shannon entropy in bits."""
    if not password:
        return 0.0
    charset_size = get_charset_size(password)
    return round(math.log2(charset_size) * len(password), 2)


def calculate_shannon_entropy(password: str) -> float:
    """Pure Shannon information entropy based on character frequency."""
    if not password:
        return 0.0
    from collections import Counter
    freq = Counter(password)
    length = len(password)
    entropy = -sum((c / length) * math.log2(c / length) for c in freq.values())
    return round(entropy * length, 2)


def estimate_crack_time(entropy_bits: float, guesses_per_second: float = 1e10) -> dict:
    """
    Estimate crack time given entropy and attacker speed.
    Default: 10 billion guesses/sec (modern GPU cracker).
    Returns dict with seconds value and human-readable display.
    """
    if entropy_bits <= 0:
        return {"seconds": 0, "display": "Instant", "rating": "Critical"}

    total_guesses = 2 ** entropy_bits
    seconds = total_guesses / (2 * guesses_per_second)  # avg = half of keyspace

    display, rating = _format_crack_time(seconds)
    return {"seconds": seconds, "display": display, "rating": rating}


def _format_crack_time(seconds: float) -> tuple:
    """Convert seconds into human-readable string and risk rating."""
    MINUTE  = 60
    HOUR    = 3600
    DAY     = 86400
    MONTH   = 2_592_000
    YEAR    = 31_536_000

    if seconds < 1:
        return "Less than a second", "Critical"
    elif seconds < MINUTE:
        return f"{int(seconds)} seconds", "Critical"
    elif seconds < HOUR:
        mins = int(seconds / MINUTE)
        return f"{mins} minute{'s' if mins > 1 else ''}", "Critical"
    elif seconds < DAY:
        hrs = int(seconds / HOUR)
        return f"{hrs} hour{'s' if hrs > 1 else ''}", "High"
    elif seconds < MONTH:
        days = int(seconds / DAY)
        return f"{days} day{'s' if days > 1 else ''}", "High"
    elif seconds < YEAR:
        months = int(seconds / MONTH)
        return f"{months} month{'s' if months > 1 else ''}", "Medium"
    elif seconds < YEAR * 100:
        years = int(seconds / YEAR)
        return f"{years} year{'s' if years > 1 else ''}", "Low"
    elif seconds < YEAR * 1_000:
        return "Centuries", "Safe"
    elif seconds < YEAR * 1_000_000:
        return "Millennia", "Safe"
    else:
        return "Beyond heat death of universe", "Safe"


def get_complexity_rating(entropy_bits: float) -> str:
    """Return human-readable complexity category based on entropy."""
    if entropy_bits < 28:   return "Very Weak"
    elif entropy_bits < 36: return "Weak"
    elif entropy_bits < 60: return "Moderate"
    elif entropy_bits < 80: return "Strong"
    elif entropy_bits < 100: return "Very Strong"
    else:                   return "Extremely Strong"


def calculate_complexity_index(password: str) -> float:
    """
    Composite complexity index (0–100) based on multiple factors:
    charset diversity, length, and entropy.
    """
    length = len(password)
    if length == 0:
        return 0.0

    entropy = calculate_entropy(password)
    charset = get_charset_size(password)

    # Factors
    length_score  = min(length / 20, 1.0) * 30       # max 30 pts at 20+ chars
    charset_score = min(charset / 94, 1.0) * 30      # max 30 pts at full charset
    entropy_score = min(entropy / 128, 1.0) * 40     # max 40 pts at 128 bits

    return round(length_score + charset_score + entropy_score, 1)

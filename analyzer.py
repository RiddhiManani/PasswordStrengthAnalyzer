"""
Password strength analysis engine — master analyzer combining all sub-modules.
"""

import re
import os
from core.patterns import (
    detect_repeated_chars, detect_sequential_pattern, detect_keyboard_pattern,
    detect_year_pattern, detect_date_pattern, count_repeated_chars
)
from core.entropy import (
    calculate_entropy, estimate_crack_time,
    get_complexity_rating, calculate_complexity_index
)
from core.breach_checker import BreachChecker
from core.recommendations import generate_recommendations, get_security_checklist
from database.db_manager import DatabaseManager

try:
    import zxcvbn as _zxcvbn
    ZXCVBN_AVAILABLE = True
except ImportError:
    ZXCVBN_AVAILABLE = False

# Load dictionary once
_DICTIONARY: set = set()
_DICT_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "dictionary_words.txt")

def _load_dictionary():
    global _DICTIONARY
    if not _DICTIONARY and os.path.exists(_DICT_FILE):
        with open(_DICT_FILE, "r", encoding="utf-8", errors="ignore") as f:
            _DICTIONARY = {line.strip().lower() for line in f if 3 < len(line.strip()) < 10}

_load_dictionary()


def analyze_password(password: str) -> dict:
    """
    Full password analysis. Returns a comprehensive result dict.
    """
    if not password:
        return _empty_result()

    breach = BreachChecker()
    db = DatabaseManager()

    # --- Character checks ---
    has_upper   = bool(re.search(r'[A-Z]', password))
    has_lower   = bool(re.search(r'[a-z]', password))
    has_numbers = bool(re.search(r'\d', password))
    has_special = bool(re.search(r'[^a-zA-Z0-9]', password))

    # --- Pattern checks ---
    has_repeated  = detect_repeated_chars(password, threshold=3)
    has_sequential = detect_sequential_pattern(password, seq_len=3)
    has_keyboard  = detect_keyboard_pattern(password, walk_len=4)
    has_year      = detect_year_pattern(password)
    has_date      = detect_date_pattern(password)
    is_common     = breach.is_common_password(password)

    # --- Dict check ---
    has_dict_word = any(
        password.lower()[i:i+l] in _DICTIONARY
        for l in range(4, min(len(password) + 1, 12))
        for i in range(len(password) - l + 1)
    )

    # --- Entropy ---
    entropy_bits = calculate_entropy(password)
    crack_info   = estimate_crack_time(entropy_bits)
    complexity_idx = calculate_complexity_index(password)
    complexity_rating = get_complexity_rating(entropy_bits)

    # --- Scoring ---
    score = _compute_score(
        password, has_upper, has_lower, has_numbers, has_special,
        has_repeated, has_sequential, has_keyboard, is_common,
        entropy_bits, breach
    )

    # Boost from zxcvbn if available
    zxcvbn_score = 0
    zxcvbn_feedback = []
    if ZXCVBN_AVAILABLE:
        try:
            zx = _zxcvbn.zxcvbn(password)
            zxcvbn_score = zx.get("score", 0)  # 0–4
            zxcvbn_feedback = zx.get("feedback", {}).get("suggestions", [])
            # Blend: our score 70% + zxcvbn 30%
            zx_normalized = (zxcvbn_score / 4) * 100
            score = int(score * 0.70 + zx_normalized * 0.30)
        except Exception:
            pass

    score = max(0, min(100, score))
    risk_level = _score_to_risk(score)

    result = {
        "password_hash":       db.hash_password(password),
        "password_masked":     db.mask_password(password),
        "strength_score":      score,
        "risk_level":          risk_level,
        "entropy_bits":        entropy_bits,
        "crack_time_display":  crack_info["display"],
        "crack_time_seconds":  crack_info["seconds"],
        "length":              len(password),
        "has_uppercase":       has_upper,
        "has_lowercase":       has_lower,
        "has_numbers":         has_numbers,
        "has_special":         has_special,
        "has_repeated":        has_repeated,
        "has_sequential":      has_sequential,
        "has_keyboard_pattern": has_keyboard,
        "has_year_pattern":    has_year,
        "has_date_pattern":    has_date,
        "is_common":           is_common,
        "has_dict_word":       has_dict_word,
        "has_personal_info":   False,  # set by caller if personal info passed
        "complexity_index":    complexity_idx,
        "complexity_rating":   complexity_rating,
        "zxcvbn_score":        zxcvbn_score,
        "zxcvbn_feedback":     zxcvbn_feedback,
        "unique_chars":        len(set(password)),
        "repeated_char_count": count_repeated_chars(password),
    }

    result["recommendations"] = generate_recommendations(result)
    result["checklist"]       = get_security_checklist(result)
    return result


def _compute_score(password, has_upper, has_lower, has_numbers, has_special,
                   has_repeated, has_sequential, has_keyboard, is_common,
                   entropy_bits, breach) -> int:
    score = 0
    length = len(password)

    # Length scoring (0–30)
    if length >= 20: score += 30
    elif length >= 16: score += 25
    elif length >= 12: score += 20
    elif length >= 10: score += 15
    elif length >= 8:  score += 10
    elif length >= 6:  score += 5
    else:              score += 0

    # Character diversity (0–30)
    if has_upper:   score += 7
    if has_lower:   score += 7
    if has_numbers: score += 8
    if has_special: score += 8

    # Entropy bonus (0–20)
    if entropy_bits >= 80:   score += 20
    elif entropy_bits >= 60: score += 15
    elif entropy_bits >= 40: score += 10
    elif entropy_bits >= 25: score += 5

    # Unique character ratio bonus (0–10)
    unique_ratio = len(set(password)) / max(length, 1)
    score += int(unique_ratio * 10)

    # Penalties
    if is_common:         score -= 40
    if has_repeated:      score -= 10
    if has_sequential:    score -= 10
    if has_keyboard:      score -= 10

    # Breach pattern penalty
    penalty = breach.get_breach_score_penalty(password)
    score -= penalty

    return max(0, min(100, score))


def _score_to_risk(score: int) -> str:
    if score < 20:   return "Critical"
    elif score < 40: return "High"
    elif score < 60: return "Medium"
    elif score < 80: return "Low"
    else:            return "Safe"


def _empty_result() -> dict:
    return {
        "password_hash": "", "password_masked": "", "strength_score": 0,
        "risk_level": "Critical", "entropy_bits": 0.0,
        "crack_time_display": "Instant", "crack_time_seconds": 0,
        "length": 0, "has_uppercase": False, "has_lowercase": False,
        "has_numbers": False, "has_special": False, "has_repeated": False,
        "has_sequential": False, "has_keyboard_pattern": False,
        "has_year_pattern": False, "has_date_pattern": False,
        "is_common": False, "has_dict_word": False, "has_personal_info": False,
        "complexity_index": 0.0, "complexity_rating": "Very Weak",
        "zxcvbn_score": 0, "zxcvbn_feedback": [],
        "unique_chars": 0, "repeated_char_count": 0,
        "recommendations": [], "checklist": []
    }

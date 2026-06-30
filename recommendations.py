"""
Security recommendations engine — generates personalized improvement suggestions.
"""

from typing import List


def generate_recommendations(analysis: dict) -> List[str]:
    """
    Given an analysis result dict, return a prioritized list of recommendations.
    """
    recs = []

    length = analysis.get("length", 0)
    score  = analysis.get("strength_score", 0)

    # Length recommendations
    if length < 8:
        recs.append("🔴 Critical: Use at least 12 characters — longer passwords are exponentially harder to crack.")
    elif length < 12:
        recs.append("🟠 Increase password length to at least 12 characters for better security.")
    elif length < 16:
        recs.append("🟡 Consider using 16+ characters for enterprise-grade security.")

    # Character diversity
    if not analysis.get("has_uppercase"):
        recs.append("🔠 Add uppercase letters (A–Z) to increase character variety.")
    if not analysis.get("has_lowercase"):
        recs.append("🔡 Add lowercase letters (a–z) to increase character variety.")
    if not analysis.get("has_numbers"):
        recs.append("🔢 Include numbers (0–9) to expand the character set.")
    if not analysis.get("has_special"):
        recs.append("✳️  Add special characters (!@#$%^&*) — they dramatically increase entropy.")

    # Pattern warnings
    if analysis.get("has_repeated"):
        recs.append("🔁 Avoid repeated characters (e.g., 'aaa', '111') — they reduce effective entropy.")
    if analysis.get("has_sequential"):
        recs.append("📈 Remove sequential patterns (abc, 123, xyz) — attackers specifically target these.")
    if analysis.get("has_keyboard_pattern"):
        recs.append("⌨️  Avoid keyboard walks (qwerty, asdf) — they are among the first patterns tried.")
    if analysis.get("is_common"):
        recs.append("💀 This password appears in breach databases — change it immediately.")

    # Entropy-based
    entropy = analysis.get("entropy_bits", 0)
    if entropy < 28:
        recs.append("⚡ Entropy is critically low — this password can be cracked in seconds.")
    elif entropy < 50:
        recs.append("⚠️  Entropy is below recommended minimum (50 bits) — add more character diversity.")
    elif entropy < 70:
        recs.append("💡 Good entropy — adding more unique characters would push this to Very Strong.")

    # Score-based general advice
    if score < 40:
        recs.append("🔑 Consider using a password manager to generate and store truly random passwords.")
    if score >= 80 and not recs:
        recs.append("✅ Excellent password! Rotate it periodically and never reuse it across services.")

    # Personal info
    if analysis.get("has_personal_info"):
        recs.append("👤 Avoid personal information (name, birthdate) — social engineering attacks exploit this.")

    # Max 6 recommendations
    return recs[:6]


def get_security_checklist(analysis: dict) -> list:
    """
    Return a checklist of security criteria with pass/fail status.
    """
    length = analysis.get("length", 0)
    return [
        {"label": "Length ≥ 12 chars",        "passed": length >= 12,                          "value": f"{length} chars"},
        {"label": "Length ≥ 16 chars",        "passed": length >= 16,                          "value": f"{length} chars"},
        {"label": "Uppercase letters",         "passed": bool(analysis.get("has_uppercase")),   "value": "A–Z"},
        {"label": "Lowercase letters",         "passed": bool(analysis.get("has_lowercase")),   "value": "a–z"},
        {"label": "Numbers included",          "passed": bool(analysis.get("has_numbers")),      "value": "0–9"},
        {"label": "Special characters",        "passed": bool(analysis.get("has_special")),      "value": "!@#$%"},
        {"label": "No repeated chars",         "passed": not analysis.get("has_repeated"),       "value": ""},
        {"label": "No sequential pattern",     "passed": not analysis.get("has_sequential"),     "value": ""},
        {"label": "No keyboard pattern",       "passed": not analysis.get("has_keyboard_pattern"), "value": ""},
        {"label": "Not in breach list",        "passed": not analysis.get("is_common"),          "value": ""},
        {"label": "Entropy ≥ 50 bits",         "passed": analysis.get("entropy_bits", 0) >= 50,  "value": f"{analysis.get('entropy_bits', 0):.1f} bits"},
        {"label": "Entropy ≥ 70 bits",         "passed": analysis.get("entropy_bits", 0) >= 70,  "value": f"{analysis.get('entropy_bits', 0):.1f} bits"},
    ]

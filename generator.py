"""
Password generation engine — 4 tiers with configurable rules.
"""

import random
import string
import secrets

TIER_CONFIG = {
    "Weak": {
        "length": (6, 8),
        "use_upper": False,
        "use_lower": True,
        "use_digits": False,
        "use_special": False,
        "description": "Low security — for testing only"
    },
    "Medium": {
        "length": (10, 12),
        "use_upper": True,
        "use_lower": True,
        "use_digits": True,
        "use_special": False,
        "description": "Basic security — personal accounts"
    },
    "Strong": {
        "length": (14, 18),
        "use_upper": True,
        "use_lower": True,
        "use_digits": True,
        "use_special": True,
        "description": "Good security — most use cases"
    },
    "Enterprise": {
        "length": (20, 32),
        "use_upper": True,
        "use_lower": True,
        "use_digits": True,
        "use_special": True,
        "description": "Maximum security — critical systems"
    }
}

SPECIAL_CHARS = "!@#$%^&*()_+-=[]{}|;:,.<>?"
AMBIGUOUS_CHARS = "0O1Il"


def generate_password(
    tier: str = "Strong",
    length: int = None,
    use_upper: bool = None,
    use_lower: bool = None,
    use_digits: bool = None,
    use_special: bool = None,
    exclude_ambiguous: bool = False,
    custom_special: str = None
) -> str:
    """
    Generate a password for the given tier with optional overrides.
    Uses secrets module for cryptographically secure randomness.
    """
    config = TIER_CONFIG.get(tier, TIER_CONFIG["Strong"])

    # Determine length
    if length is None:
        lo, hi = config["length"]
        length = secrets.randbelow(hi - lo + 1) + lo

    # Determine charset flags
    use_upper   = config["use_upper"]   if use_upper   is None else use_upper
    use_lower   = config["use_lower"]   if use_lower   is None else use_lower
    use_digits  = config["use_digits"]  if use_digits  is None else use_digits
    use_special = config["use_special"] if use_special is None else use_special

    # Build charset
    charset = ""
    guaranteed = []

    if use_lower:
        chars = string.ascii_lowercase
        if exclude_ambiguous:
            chars = "".join(c for c in chars if c not in AMBIGUOUS_CHARS)
        charset += chars
        guaranteed.append(secrets.choice(chars))

    if use_upper:
        chars = string.ascii_uppercase
        if exclude_ambiguous:
            chars = "".join(c for c in chars if c not in AMBIGUOUS_CHARS)
        charset += chars
        guaranteed.append(secrets.choice(chars))

    if use_digits:
        chars = string.digits
        if exclude_ambiguous:
            chars = "".join(c for c in chars if c not in AMBIGUOUS_CHARS)
        charset += chars
        guaranteed.append(secrets.choice(chars))

    if use_special:
        chars = custom_special if custom_special else SPECIAL_CHARS
        charset += chars
        guaranteed.append(secrets.choice(chars))

    if not charset:
        charset = string.ascii_lowercase
        guaranteed.append(secrets.choice(charset))

    # Fill remaining length
    remaining = length - len(guaranteed)
    password_chars = guaranteed + [secrets.choice(charset) for _ in range(remaining)]

    # Shuffle securely
    random.SystemRandom().shuffle(password_chars)
    return "".join(password_chars)


def generate_memorable_password(word_count: int = 4) -> str:
    """Generate a passphrase-style memorable password."""
    # Simple word list
    words = [
        "Tiger", "Ocean", "Flame", "Storm", "Eagle", "River", "Solar",
        "Frost", "Blaze", "Cyber", "Steel", "Pixel", "Nexus", "Sigma",
        "Alpha", "Omega", "Delta", "Nova", "Pulse", "Forge", "Vault",
        "Ghost", "Raven", "Cobra", "Hydra"
    ]
    chosen = [secrets.choice(words) for _ in range(word_count)]
    number = secrets.randbelow(9999)
    special = secrets.choice("!@#$%")
    return "".join(chosen) + str(number) + special


def generate_batch(tier: str, count: int = 5, **kwargs) -> list:
    """Generate multiple passwords of the same tier."""
    return [generate_password(tier, **kwargs) for _ in range(count)]

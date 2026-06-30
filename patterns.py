"""
Pattern detection engine — keyboard walks, sequential patterns, repeated chars.
"""

import re

# Common keyboard walk patterns (rows, columns, diagonals)
KEYBOARD_ROWS = [
    "qwertyuiop", "asdfghjkl", "zxcvbnm",
    "1234567890", "qwerty", "asdf", "zxcv"
]

KEYBOARD_ADJACENCY = {
    'q': ['w', 'a', 's'], 'w': ['q', 'e', 'a', 's', 'd'],
    'e': ['w', 'r', 's', 'd', 'f'], 'r': ['e', 't', 'd', 'f', 'g'],
    't': ['r', 'y', 'f', 'g', 'h'], 'y': ['t', 'u', 'g', 'h', 'j'],
    'u': ['y', 'i', 'h', 'j', 'k'], 'i': ['u', 'o', 'j', 'k', 'l'],
    'o': ['i', 'p', 'k', 'l'], 'p': ['o', 'l'],
    'a': ['q', 'w', 's', 'z'], 's': ['a', 'w', 'e', 'd', 'z', 'x'],
    'd': ['s', 'e', 'r', 'f', 'x', 'c'], 'f': ['d', 'r', 't', 'g', 'c', 'v'],
    'g': ['f', 't', 'y', 'h', 'v', 'b'], 'h': ['g', 'y', 'u', 'j', 'b', 'n'],
    'j': ['h', 'u', 'i', 'k', 'n', 'm'], 'k': ['j', 'i', 'o', 'l', 'm'],
    'l': ['k', 'o', 'p'], 'z': ['a', 's', 'x'],
    'x': ['z', 's', 'd', 'c'], 'c': ['x', 'd', 'f', 'v'],
    'v': ['c', 'f', 'g', 'b'], 'b': ['v', 'g', 'h', 'n'],
    'n': ['b', 'h', 'j', 'm'], 'm': ['n', 'j', 'k'],
}

COMMON_SEQUENCES = [
    "abcdefghijklmnopqrstuvwxyz",
    "zyxwvutsrqponmlkjihgfedcba",
    "0123456789", "9876543210",
    "abcabc", "abcd", "1234", "2345", "3456", "4567",
    "5678", "6789", "7890", "0987", "9876", "8765",
    "qwerty", "asdfgh", "zxcvbn", "password", "letmein",
]


def detect_repeated_chars(password: str, threshold: int = 3) -> bool:
    """Detect runs of the same character repeated >= threshold times."""
    pattern = re.compile(r'(.)\1{' + str(threshold - 1) + r',}')
    return bool(pattern.search(password.lower()))


def detect_sequential_pattern(password: str, seq_len: int = 3) -> bool:
    """Detect sequential letter or number runs."""
    p = password.lower()
    for i in range(len(p) - seq_len + 1):
        chunk = p[i:i + seq_len]
        # ascending chars
        if all(ord(chunk[j + 1]) - ord(chunk[j]) == 1 for j in range(len(chunk) - 1)):
            return True
        # descending chars
        if all(ord(chunk[j]) - ord(chunk[j + 1]) == 1 for j in range(len(chunk) - 1)):
            return True
    return False


def detect_keyboard_pattern(password: str, walk_len: int = 4) -> bool:
    """Detect keyboard walk patterns of length >= walk_len."""
    p = password.lower()
    # Check against known keyboard rows
    for row in KEYBOARD_ROWS:
        if len(row) >= walk_len:
            for i in range(len(row) - walk_len + 1):
                if row[i:i + walk_len] in p:
                    return True
    # Adjacency walk detection
    for i in range(len(p) - walk_len + 1):
        is_walk = True
        for j in range(walk_len - 1):
            c = p[i + j]
            n = p[i + j + 1]
            if c not in KEYBOARD_ADJACENCY or n not in KEYBOARD_ADJACENCY.get(c, []):
                is_walk = False
                break
        if is_walk:
            return True
    return False


def detect_dictionary_word(password: str, dictionary: set) -> bool:
    """Check if the password contains a dictionary word (>=4 chars)."""
    p = password.lower()
    # Check whole password and substrings of length >= 4
    for length in range(4, len(p) + 1):
        for start in range(len(p) - length + 1):
            if p[start:start + length] in dictionary:
                return True
    return False


def count_repeated_chars(password: str) -> int:
    """Count how many characters appear more than once."""
    from collections import Counter
    counts = Counter(password.lower())
    return sum(1 for c, cnt in counts.items() if cnt > 1)


def detect_year_pattern(password: str) -> bool:
    """Detect 4-digit year-like patterns (1900–2099)."""
    return bool(re.search(r'(19|20)\d{2}', password))


def detect_date_pattern(password: str) -> bool:
    """Detect common date formats."""
    patterns = [
        r'\d{2}[/-]\d{2}[/-]\d{4}',
        r'\d{4}[/-]\d{2}[/-]\d{2}',
        r'\d{8}',  # DDMMYYYY or MMDDYYYY
    ]
    return any(re.search(p, password) for p in patterns)


def get_charset_size(password: str) -> int:
    """Return the effective character set size used in the password."""
    size = 0
    if re.search(r'[a-z]', password): size += 26
    if re.search(r'[A-Z]', password): size += 26
    if re.search(r'\d', password):    size += 10
    if re.search(r'[^a-zA-Z0-9]', password): size += 32
    return max(size, 1)

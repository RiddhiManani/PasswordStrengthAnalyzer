"""
Custom wordlist generator — creates variations from personal information.
"""

import itertools
import os
import csv
from typing import List, Dict


LEET_MAP = {
    'a': ['4', '@'], 'e': ['3'], 'i': ['1', '!'],
    'o': ['0'], 's': ['5', '$'], 't': ['7'],
    'l': ['1'], 'b': ['8'], 'g': ['9'],
}

COMMON_SUFFIXES = [
    "123", "1234", "12345", "!", "!!", "@", "#", "1", "2", "01",
    "007", "999", "2020", "2021", "2022", "2023", "2024", "2025",
]

COMMON_PREFIXES = ["", "The", "My", "I", "we", "go", "super", "mega"]


class WordlistGenerator:

    def __init__(self, inputs: Dict):
        self.name       = inputs.get("name", "")
        self.birth_date = inputs.get("birth_date", "")          # DDMMYYYY or similar
        self.pet_name   = inputs.get("pet_name", "")
        self.fav_number = str(inputs.get("fav_number", ""))
        self.keywords   = inputs.get("keywords", [])            # list of str
        self.wordlist   = set()

    def generate(self) -> List[str]:
        """Run all generators and return sorted unique wordlist."""
        self.wordlist.clear()

        base_words = self._collect_base_words()

        for word in base_words:
            if not word:
                continue
            self._add_case_variations(word)
            self._add_leet_variations(word)
            self._add_suffix_variations(word)
            self._add_year_variations(word)
            self._add_number_variations(word)
            self._add_symbol_variations(word)
            self._add_combination_variations(base_words)

        # Filter: only include strings between 4 and 20 chars
        result = sorted(w for w in self.wordlist if 4 <= len(w) <= 20)
        return result

    def _collect_base_words(self) -> List[str]:
        words = []
        for field in [self.name, self.pet_name]:
            if field:
                parts = field.strip().split()
                words.extend(parts)
                if len(parts) > 1:
                    words.append("".join(parts))   # FirstLast

        # Extract date parts
        if self.birth_date:
            clean = self.birth_date.replace("/", "").replace("-", "").strip()
            words.append(clean)
            if len(clean) >= 4:
                words.append(clean[-4:])  # year portion
            if len(clean) >= 2:
                words.append(clean[:2])   # day or month

        if self.fav_number:
            words.append(self.fav_number)

        words.extend(self.keywords)
        return [w for w in words if w]

    def _add_case_variations(self, word: str):
        w = word.strip()
        self.wordlist.update([
            w.lower(),
            w.upper(),
            w.capitalize(),
            w.title(),
            w[0].upper() + w[1:].lower() if len(w) > 1 else w.upper(),
        ])

    def _add_leet_variations(self, word: str):
        variations = {word.lower()}
        for char, replacements in LEET_MAP.items():
            new_variations = set()
            for v in variations:
                if char in v:
                    for r in replacements:
                        new_variations.add(v.replace(char, r, 1))  # replace first only
            variations.update(new_variations)
        self.wordlist.update(variations)

    def _add_suffix_variations(self, word: str):
        for suffix in COMMON_SUFFIXES:
            self.wordlist.add(word + suffix)
            self.wordlist.add(word.capitalize() + suffix)

    def _add_year_variations(self, word: str):
        for year in range(1980, 2026):
            self.wordlist.add(word + str(year))
            self.wordlist.add(word.capitalize() + str(year))
            self.wordlist.add(str(year) + word)
        # Short years
        for yr in range(70, 100):
            self.wordlist.add(word + str(yr))
        for yr in range(0, 30):
            self.wordlist.add(word + f"{yr:02d}")

    def _add_number_variations(self, word: str):
        for n in range(0, 100):
            self.wordlist.add(word + str(n))
        if self.fav_number:
            self.wordlist.add(word + self.fav_number)
            self.wordlist.add(self.fav_number + word)

    def _add_symbol_variations(self, word: str):
        symbols = ["!", "@", "#", "$", "*", "_", "-", "."]
        for sym in symbols:
            self.wordlist.add(word + sym)
            self.wordlist.add(sym + word)
            self.wordlist.add(word.capitalize() + sym + "1")

    def _add_combination_variations(self, base_words: List[str]):
        """Combine pairs of base words."""
        for w1, w2 in itertools.permutations(base_words[:5], 2):
            if w1 and w2:
                self.wordlist.add(w1 + w2)
                self.wordlist.add(w1.capitalize() + w2)
                self.wordlist.add(w1 + "_" + w2)

    def export_txt(self, filepath: str, words: List[str]) -> bool:
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("\n".join(words))
            return True
        except Exception:
            return False

    def export_csv(self, filepath: str, words: List[str]) -> bool:
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["index", "word", "length"])
                for i, word in enumerate(words, 1):
                    writer.writerow([i, word, len(word)])
            return True
        except Exception:
            return False

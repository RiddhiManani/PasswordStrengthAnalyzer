# 🔒 PassGuard — Password Strength Analyzer & Security Intelligence Dashboard

A professional-grade cybersecurity desktop application for analyzing password strength,
calculating entropy, detecting attack patterns, generating secure passwords,
building custom wordlists, and visualizing security metrics through a modern dark dashboard.

---

## Features

| Module | Capabilities |
|---|---|
| **Password Analyzer** | Real-time scoring (0–100), entropy, crack time, 12-point checklist, zxcvbn integration |
| **Password Generator** | 4 tiers (Weak / Medium / Strong / Enterprise), configurable options, batch generation |
| **Wordlist Generator** | Personal info → leet/case/year/symbol variations, TXT + CSV export |
| **Analytics Center** | 5 interactive charts: strength dist, risk donut, entropy histogram, char usage, trend |
| **Security Reports** | PDF reports via ReportLab with full analysis summary |
| **Dashboard** | Live metric cards, circular gauge, trend line |
| **Settings** | Dark/Light theme toggle, preferences, history management |

---

## Quick Start

### 1. Install dependencies
```bash
pip install customtkinter zxcvbn matplotlib pandas reportlab Pillow numpy
```

### 2. Run the application
```bash
python main.py
```

---

## Project Structure

```
password_analyzer/
├── main.py                  # Entry point
├── core/                    # Business logic
│   ├── analyzer.py          # Master analysis engine
│   ├── entropy.py           # Entropy & crack time
│   ├── patterns.py          # Pattern detection
│   ├── generator.py         # Password generator
│   ├── wordlist.py          # Wordlist engine
│   ├── breach_checker.py    # Offline breach check
│   └── recommendations.py  # Recommendation engine
├── database/
│   ├── db_manager.py        # SQLite CRUD
│   └── models.py            # Table schemas
├── ui/
│   ├── app.py               # Root window & navigation
│   ├── theme.py             # Dark/light token system
│   ├── components/          # Reusable widgets
│   │   ├── sidebar.py
│   │   ├── cards.py
│   │   ├── gauge.py         # Circular gauge + bars
│   │   └── chart_frame.py
│   └── views/               # Full-page views
│       ├── dashboard_view.py
│       ├── analyzer_view.py
│       ├── generator_view.py
│       ├── wordlist_view.py
│       ├── analytics_view.py
│       ├── reports_view.py
│       └── settings_view.py
├── analytics/
│   ├── charts.py            # Matplotlib chart builders
│   └── stats.py             # Aggregation queries
├── reports/
│   └── pdf_generator.py     # ReportLab PDF builder
└── data/
    ├── common_passwords.txt
    └── dictionary_words.txt
```

---

## Scoring System

| Score | Risk Level | Description |
|---|---|---|
| 0–19 | Critical | Crackable in seconds |
| 20–39 | High | Crackable in hours/days |
| 40–59 | Medium | Moderate resistance |
| 60–79 | Low | Good security |
| 80–100 | Safe | Enterprise-grade |

---

## Tech Stack

- **GUI** — CustomTkinter 5.2.2
- **Analysis** — zxcvbn + custom scoring engine
- **Charts** — Matplotlib 3.8
- **Database** — SQLite (via sqlite3)
- **PDF** — ReportLab 4.0
- **Data** — Pandas, NumPy

---

## Security Notes

- Passwords are **never stored in plaintext** — only SHA-256 hashes and masked versions
- Breach checking is **fully offline** — no network requests
- All analysis runs locally on your machine

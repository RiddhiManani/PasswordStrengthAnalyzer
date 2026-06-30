"""
Theme token system — single source of truth for colors, fonts, and sizes.
Supports dark / light toggle.
"""

DARK_THEME = {
    # Backgrounds
    "bg_primary":    "#0d1117",
    "bg_secondary":  "#161b22",
    "bg_surface":    "#1c2128",
    "bg_card":       "#21262d",
    "bg_sidebar":    "#0d1117",
    "bg_header":     "#161b22",
    "bg_input":      "#0d1117",

    # Borders
    "border":        "#30363d",
    "border_focus":  "#00d4ff",
    "border_hover":  "#4a5568",

    # Accents
    "accent":        "#00d4ff",
    "accent_hover":  "#33ddff",
    "accent2":       "#7c3aed",
    "accent2_hover": "#9d4edd",

    # Status colors
    "critical":      "#ff3860",
    "high":          "#ff8c00",
    "medium":        "#ffd700",
    "low":           "#00d4ff",
    "safe":          "#00ff88",

    # Text
    "text_primary":  "#e6edf3",
    "text_secondary":"#8b949e",
    "text_dim":      "#484f58",
    "text_accent":   "#00d4ff",

    # Buttons
    "btn_primary":   "#00d4ff",
    "btn_primary_fg":"#0d1117",
    "btn_secondary": "#21262d",
    "btn_secondary_fg": "#e6edf3",
    "btn_danger":    "#ff3860",
    "btn_danger_fg": "#ffffff",
    "btn_success":   "#00ff88",
    "btn_success_fg":"#0d1117",

    # Sidebar nav
    "nav_active_bg": "#21262d",
    "nav_active_fg": "#00d4ff",
    "nav_hover_bg":  "#161b22",
    "nav_idle_fg":   "#8b949e",

    # Score gradient stops
    "score_0":  "#ff3860",
    "score_25": "#ff8c00",
    "score_50": "#ffd700",
    "score_75": "#00d4ff",
    "score_100":"#00ff88",
}

LIGHT_THEME = {
    "bg_primary":    "#f0f4f8",
    "bg_secondary":  "#ffffff",
    "bg_surface":    "#f8fafc",
    "bg_card":       "#ffffff",
    "bg_sidebar":    "#1a202c",
    "bg_header":     "#ffffff",
    "bg_input":      "#ffffff",

    "border":        "#e2e8f0",
    "border_focus":  "#0070c0",
    "border_hover":  "#b0bec5",

    "accent":        "#0070c0",
    "accent_hover":  "#005fa3",
    "accent2":       "#6d28d9",
    "accent2_hover": "#5b21b6",

    "critical":      "#e53e3e",
    "high":          "#dd6b20",
    "medium":        "#d69e2e",
    "low":           "#0070c0",
    "safe":          "#38a169",

    "text_primary":  "#1a202c",
    "text_secondary":"#4a5568",
    "text_dim":      "#a0aec0",
    "text_accent":   "#0070c0",

    "btn_primary":   "#0070c0",
    "btn_primary_fg":"#ffffff",
    "btn_secondary": "#e2e8f0",
    "btn_secondary_fg": "#1a202c",
    "btn_danger":    "#e53e3e",
    "btn_danger_fg": "#ffffff",
    "btn_success":   "#38a169",
    "btn_success_fg":"#ffffff",

    "nav_active_bg": "#2d3748",
    "nav_active_fg": "#00d4ff",
    "nav_hover_bg":  "#2d3748",
    "nav_idle_fg":   "#a0aec0",

    "score_0":  "#e53e3e",
    "score_25": "#dd6b20",
    "score_50": "#d69e2e",
    "score_75": "#0070c0",
    "score_100":"#38a169",
}


FONTS = {
    "title":    ("Consolas", 22, "bold"),
    "h1":       ("Consolas", 18, "bold"),
    "h2":       ("Consolas", 14, "bold"),
    "h3":       ("Consolas", 11, "bold"),
    "body":     ("Consolas", 10),
    "body_sm":  ("Consolas", 9),
    "caption":  ("Consolas", 8),
    "code":     ("Courier New", 11),
    "metric":   ("Consolas", 28, "bold"),
    "metric_sm":("Consolas", 18, "bold"),
}

SIZES = {
    "sidebar_width":   210,
    "header_height":   54,
    "card_height":     100,
    "corner_radius":   10,
    "btn_radius":      8,
    "pad_x":           16,
    "pad_y":           12,
    "icon_size":       20,
}

# Score → color mapping
RISK_COLORS = {
    "Critical": "#ff3860",
    "High":     "#ff8c00",
    "Medium":   "#ffd700",
    "Low":      "#00d4ff",
    "Safe":     "#00ff88",
    "Unknown":  "#8b949e",
}

RISK_ICONS = {
    "Critical": "💀",
    "High":     "🔴",
    "Medium":   "🟡",
    "Low":      "🟢",
    "Safe":     "✅",
    "Unknown":  "❓",
}

NAV_ITEMS = [
    {"id": "dashboard",  "label": "Dashboard",      "icon": "⬛"},
    {"id": "analyzer",   "label": "Analyzer",        "icon": "🔍"},
    {"id": "generator",  "label": "Generator",       "icon": "⚙"},
    {"id": "wordlist",   "label": "Wordlist",         "icon": "📋"},
    {"id": "analytics",  "label": "Analytics",        "icon": "📊"},
    {"id": "reports",    "label": "Reports",          "icon": "📄"},
    {"id": "settings",   "label": "Settings",         "icon": "🔧"},
]


_current_theme = "dark"

def get_theme() -> dict:
    return DARK_THEME if _current_theme == "dark" else LIGHT_THEME

def toggle_theme():
    global _current_theme
    _current_theme = "light" if _current_theme == "dark" else "dark"
    return _current_theme

def is_dark() -> bool:
    return _current_theme == "dark"

def score_to_color(score: int) -> str:
    """Interpolate score (0–100) to a hex color."""
    if score < 20:   return RISK_COLORS["Critical"]
    elif score < 40: return RISK_COLORS["High"]
    elif score < 60: return RISK_COLORS["Medium"]
    elif score < 80: return RISK_COLORS["Low"]
    else:            return RISK_COLORS["Safe"]

def risk_to_color(risk: str) -> str:
    return RISK_COLORS.get(risk, RISK_COLORS["Unknown"])

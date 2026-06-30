"""
Metric card components for the dashboard.
"""
import customtkinter as ctk
from ui.theme import get_theme, FONTS, score_to_color


class MetricCard(ctk.CTkFrame):
    """A single dashboard metric tile."""

    def __init__(self, parent, icon: str, title: str, value: str,
                 subtitle: str = "", accent_color: str = None, **kwargs):
        t = get_theme()
        super().__init__(
            parent,
            corner_radius=12,
            fg_color=t["bg_card"],
            border_width=1,
            border_color=t["border"],
            **kwargs
        )
        self._accent = accent_color or t["accent"]
        self._build(icon, title, value, subtitle)

    def _build(self, icon, title, value, subtitle):
        t = get_theme()

        # Accent top bar
        accent_bar = ctk.CTkFrame(self, height=3, corner_radius=0, fg_color=self._accent)
        accent_bar.pack(fill="x", side="top")

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=14, pady=10)

        # Top row: icon + title
        top = ctk.CTkFrame(content, fg_color="transparent")
        top.pack(fill="x")
        ctk.CTkLabel(top, text=icon, font=("Consolas", 20),
                     text_color=self._accent).pack(side="left")
        ctk.CTkLabel(top, text=title, font=("Consolas", 9),
                     text_color=t["text_secondary"], anchor="w").pack(
            side="left", padx=(6, 0))

        # Value
        self._value_label = ctk.CTkLabel(
            content, text=value,
            font=("Consolas", 26, "bold"),
            text_color=t["text_primary"]
        )
        self._value_label.pack(anchor="w", pady=(4, 0))

        # Subtitle
        if subtitle:
            self._sub_label = ctk.CTkLabel(
                content, text=subtitle, font=("Consolas", 8),
                text_color=t["text_secondary"], anchor="w"
            )
            self._sub_label.pack(anchor="w")
        else:
            self._sub_label = None

    def update_value(self, value: str, subtitle: str = None):
        self._value_label.configure(text=value)
        if subtitle is not None and self._sub_label:
            self._sub_label.configure(text=subtitle)


class RiskCard(ctk.CTkFrame):
    """Card showing risk level with colour coding."""

    RISK_COLORS = {
        "Critical": "#ff3860", "High": "#ff8c00",
        "Medium": "#ffd700",  "Low": "#00d4ff", "Safe": "#00ff88"
    }
    RISK_ICONS = {
        "Critical": "💀", "High": "🔴", "Medium": "🟡",
        "Low": "🟢",     "Safe": "✅", "Unknown": "❓"
    }

    def __init__(self, parent, risk_level: str = "Unknown", **kwargs):
        t = get_theme()
        color = self.RISK_COLORS.get(risk_level, "#8b949e")
        super().__init__(
            parent, corner_radius=12,
            fg_color=t["bg_card"],
            border_width=2,
            border_color=color,
            **kwargs
        )
        self._risk = risk_level
        self._color = color
        self._build()

    def _build(self):
        t = get_theme()
        ctk.CTkLabel(
            self, text="RISK LEVEL", font=("Consolas", 8),
            text_color=t["text_secondary"]
        ).pack(pady=(10, 0))

        icon = self.RISK_ICONS.get(self._risk, "❓")
        ctk.CTkLabel(
            self, text=icon, font=("Consolas", 32)
        ).pack()

        self._risk_label = ctk.CTkLabel(
            self, text=self._risk,
            font=("Consolas", 14, "bold"),
            text_color=self._color
        )
        self._risk_label.pack(pady=(0, 10))

    def update_risk(self, risk_level: str):
        color = self.RISK_COLORS.get(risk_level, "#8b949e")
        icon  = self.RISK_ICONS.get(risk_level, "❓")
        self._risk_label.configure(text=risk_level, text_color=color)
        self.configure(border_color=color)

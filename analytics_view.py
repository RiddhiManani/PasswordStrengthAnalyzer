"""
Analytics Center view — all 5 charts in a grid.
"""
import customtkinter as ctk
from ui.theme import get_theme
from ui.components.chart_frame import ChartFrame
from analytics.stats import get_chart_data
from analytics.charts import (
    create_strength_distribution_chart,
    create_risk_donut_chart,
    create_entropy_histogram,
    create_char_usage_chart,
    create_trend_chart,
)


class AnalyticsView(ctk.CTkScrollableFrame):
    def __init__(self, parent, **kwargs):
        t = get_theme()
        super().__init__(master=parent, fg_color=t["bg_primary"])
        self._build()

    def _build(self):
        t = get_theme()

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(hdr, text="Analytics Center",
                     font=("Consolas", 20, "bold"),
                     text_color=t["text_primary"]).pack(side="left")
        ctk.CTkButton(
            hdr, text="⟳ Refresh", width=100, height=30,
            font=("Consolas", 10), corner_radius=8,
            fg_color=t["bg_card"], hover_color=t["border"],
            text_color=t["accent"], border_width=1, border_color=t["border"],
            command=self.refresh
        ).pack(side="right")

        # Row 1: Strength dist + Risk donut
        row1 = ctk.CTkFrame(self, fg_color="transparent")
        row1.pack(fill="x", padx=20, pady=(8, 0))
        row1.columnconfigure((0, 1), weight=1)

        self._chart_strength = ChartFrame(row1, title="Strength Score Distribution")
        self._chart_strength.grid(row=0, column=0, padx=(0, 8), pady=0, sticky="nsew")

        self._chart_risk = ChartFrame(row1, title="Risk Level Distribution")
        self._chart_risk.grid(row=0, column=1, padx=(8, 0), pady=0, sticky="nsew")

        # Row 2: Entropy + Char usage
        row2 = ctk.CTkFrame(self, fg_color="transparent")
        row2.pack(fill="x", padx=20, pady=12)
        row2.columnconfigure((0, 1), weight=1)

        self._chart_entropy = ChartFrame(row2, title="Entropy Distribution")
        self._chart_entropy.grid(row=0, column=0, padx=(0, 8), pady=0, sticky="nsew")

        self._chart_chars = ChartFrame(row2, title="Character Type Usage")
        self._chart_chars.grid(row=0, column=1, padx=(8, 0), pady=0, sticky="nsew")

        # Row 3: Trend (full width)
        self._chart_trend = ChartFrame(self, title="Security Score Trend (Last 30 Analyses)")
        self._chart_trend.pack(fill="x", padx=20, pady=(0, 16))

        self.refresh()

    def refresh(self):
        data = get_chart_data()
        try:
            self._chart_strength.set_figure(
                create_strength_distribution_chart(data["score_distribution"]))
            self._chart_risk.set_figure(
                create_risk_donut_chart(data["risk_distribution"]))
            self._chart_entropy.set_figure(
                create_entropy_histogram(data["entropy_distribution"]))
            self._chart_chars.set_figure(
                create_char_usage_chart(data["char_usage"]))
            self._chart_trend.set_figure(
                create_trend_chart(data["trend_data"]))
        except Exception as e:
            print(f"Analytics chart error: {e}")

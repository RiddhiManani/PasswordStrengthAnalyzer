"""
Main Security Dashboard view — live metric cards + charts.
"""
import customtkinter as ctk
from ui.theme import get_theme
from ui.components.cards import MetricCard
from ui.components.gauge import CircularGauge
from ui.components.chart_frame import ChartFrame
from analytics.stats import get_dashboard_stats, get_chart_data
from analytics.charts import (
    create_strength_distribution_chart,
    create_risk_donut_chart,
    create_trend_chart,
    create_char_usage_chart,
)


class DashboardView(ctk.CTkScrollableFrame):
    def __init__(self, parent, **kwargs):
        t = get_theme()
        super().__init__(master=parent, fg_color=t["bg_primary"])
        self._build()

    def _build(self):
        t = get_theme()

        # ── Page header ────────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(hdr, text="Security Dashboard",
                     font=("Consolas", 20, "bold"),
                     text_color=t["text_primary"]).pack(side="left")
        self._refresh_btn = ctk.CTkButton(
            hdr, text="⟳  Refresh", width=100, height=30,
            font=("Consolas", 10), corner_radius=8,
            fg_color=t["bg_card"], hover_color=t["border"],
            text_color=t["accent"], border_width=1, border_color=t["border"],
            command=self.refresh
        )
        self._refresh_btn.pack(side="right")

        # ── Metric cards row ───────────────────────────────────────────────────
        cards_row = ctk.CTkFrame(self, fg_color="transparent")
        cards_row.pack(fill="x", padx=20, pady=(8, 0))
        cards_row.columnconfigure((0, 1, 2, 3), weight=1, uniform="card")

        self._card_total   = MetricCard(cards_row, "🔢", "TOTAL ANALYZED", "0",
                                         "passwords checked", t["accent"])
        self._card_weak    = MetricCard(cards_row, "⚠", "WEAK DETECTED",  "0",
                                         "critical + high risk", t["critical"])
        self._card_score   = MetricCard(cards_row, "⭐", "AVG SCORE",      "0",
                                         "out of 100", t["medium"])
        self._card_entropy = MetricCard(cards_row, "📐", "AVG ENTROPY",    "0",
                                         "bits", t["accent2"])

        self._card_total.grid(  row=0, column=0, padx=(0, 6), pady=4, sticky="nsew")
        self._card_weak.grid(   row=0, column=1, padx=6,      pady=4, sticky="nsew")
        self._card_score.grid(  row=0, column=2, padx=6,      pady=4, sticky="nsew")
        self._card_entropy.grid(row=0, column=3, padx=(6, 0), pady=4, sticky="nsew")

        # ── Second row: gauge + distribution + trend ───────────────────────────
        mid = ctk.CTkFrame(self, fg_color="transparent")
        mid.pack(fill="x", padx=20, pady=12)
        mid.columnconfigure(0, weight=0)
        mid.columnconfigure(1, weight=1)
        mid.columnconfigure(2, weight=1)

        # Circular gauge
        gauge_card = ctk.CTkFrame(mid, corner_radius=12,
                                   fg_color=t["bg_card"],
                                   border_width=1, border_color=t["border"])
        gauge_card.grid(row=0, column=0, padx=(0, 8), pady=0, sticky="nsew")
        ctk.CTkLabel(gauge_card, text="SECURITY GAUGE",
                     font=("Consolas", 9), text_color=t["text_secondary"]
                     ).pack(pady=(10, 0))
        self._gauge = CircularGauge(gauge_card, size=160, bg=t["bg_card"])
        self._gauge.pack(padx=20, pady=(4, 12))

        # Strength distribution chart
        self._chart_dist = ChartFrame(mid, title="Strength Distribution")
        self._chart_dist.grid(row=0, column=1, padx=8, pady=0, sticky="nsew")

        # Risk donut
        self._chart_risk = ChartFrame(mid, title="Risk Level Distribution")
        self._chart_risk.grid(row=0, column=2, padx=(8, 0), pady=0, sticky="nsew")

        # ── Third row: trend + char usage ─────────────────────────────────────
        bot = ctk.CTkFrame(self, fg_color="transparent")
        bot.pack(fill="x", padx=20, pady=(0, 16))
        bot.columnconfigure(0, weight=2)
        bot.columnconfigure(1, weight=1)

        self._chart_trend = ChartFrame(bot, title="Security Score Trend")
        self._chart_trend.grid(row=0, column=0, padx=(0, 8), pady=0, sticky="nsew")

        self._chart_chars = ChartFrame(bot, title="Character Usage")
        self._chart_chars.grid(row=0, column=1, padx=(8, 0), pady=0, sticky="nsew")

        # Initial load
        self.refresh()

    def refresh(self):
        stats  = get_dashboard_stats()
        charts = get_chart_data()

        # Update cards
        self._card_total.update_value(str(stats["total_analyzed"]))
        self._card_weak.update_value(str(stats["weak_count"]))
        self._card_score.update_value(str(stats["average_score"]))
        self._card_entropy.update_value(f"{stats['average_entropy']:.1f}")

        # Update gauge
        self._gauge.set_score(int(stats["average_score"]))

        # Charts
        try:
            self._chart_dist.set_figure(
                create_strength_distribution_chart(charts["score_distribution"]))
            self._chart_risk.set_figure(
                create_risk_donut_chart(charts["risk_distribution"]))
            self._chart_trend.set_figure(
                create_trend_chart(charts["trend_data"]))
            self._chart_chars.set_figure(
                create_char_usage_chart(charts["char_usage"]))
        except Exception as e:
            print(f"Chart render error: {e}")

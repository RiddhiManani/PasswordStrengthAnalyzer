"""
Chart builders — Matplotlib figures embedded in CustomTkinter frames.
"""

import matplotlib
matplotlib.use("TkAgg")          # TkAgg for embedded display; Agg used implicitly when no window
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
import numpy as np

# Cybersecurity color palette
COLORS = {
    "bg":         "#0d1117",
    "surface":    "#161b22",
    "border":     "#30363d",
    "accent":     "#00d4ff",
    "accent2":    "#7c3aed",
    "green":      "#00ff88",
    "yellow":     "#ffd700",
    "orange":     "#ff8c00",
    "red":        "#ff3860",
    "text":       "#e6edf3",
    "text_dim":   "#8b949e",
    "Critical":   "#ff3860",
    "High":       "#ff8c00",
    "Medium":     "#ffd700",
    "Low":        "#00d4ff",
    "Safe":       "#00ff88",
    "Unknown":    "#8b949e",
}

def _apply_dark_style(fig, ax_list=None):
    fig.patch.set_facecolor(COLORS["surface"])
    axes = ax_list or fig.get_axes()
    for ax in axes:
        ax.set_facecolor(COLORS["bg"])
        ax.tick_params(colors=COLORS["text_dim"], labelsize=8)
        ax.spines["bottom"].set_color(COLORS["border"])
        ax.spines["left"].set_color(COLORS["border"])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.xaxis.label.set_color(COLORS["text_dim"])
        ax.yaxis.label.set_color(COLORS["text_dim"])
        if ax.get_title():
            ax.title.set_color(COLORS["text"])


def create_strength_distribution_chart(scores: list) -> Figure:
    """Histogram of strength scores bucketed into ranges."""
    fig, ax = plt.subplots(figsize=(5, 3), dpi=90)
    _apply_dark_style(fig, [ax])

    if not scores:
        ax.text(0.5, 0.5, "No data yet", ha="center", va="center",
                color=COLORS["text_dim"], fontsize=11, transform=ax.transAxes)
        ax.set_title("Strength Distribution", color=COLORS["text"], pad=10)
        plt.tight_layout()
        return fig

    bins = [0, 20, 40, 60, 80, 100]
    labels = ["Critical", "High", "Medium", "Low", "Safe"]
    bin_colors = [COLORS["Critical"], COLORS["High"], COLORS["Medium"], COLORS["Low"], COLORS["Safe"]]

    counts, _ = np.histogram(scores, bins=bins)
    x = range(len(labels))
    bars = ax.bar(x, counts, color=bin_colors, edgecolor=COLORS["border"], linewidth=0.5)

    for bar, count in zip(bars, counts):
        if count > 0:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                    str(count), ha="center", va="bottom", color=COLORS["text"], fontsize=8)

    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("Count", fontsize=8)
    ax.set_title("Strength Distribution", color=COLORS["text"], pad=10, fontsize=10)
    ax.yaxis.grid(True, color=COLORS["border"], linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    plt.tight_layout(pad=1.5)
    return fig


def create_risk_donut_chart(risk_dist: dict) -> Figure:
    """Donut chart of risk level distribution."""
    fig, ax = plt.subplots(figsize=(4, 3.5), dpi=90, subplot_kw=dict(aspect="equal"))
    _apply_dark_style(fig, [ax])

    order = ["Critical", "High", "Medium", "Low", "Safe"]
    labels, sizes, colors = [], [], []
    for level in order:
        v = risk_dist.get(level, 0)
        if v > 0:
            labels.append(f"{level}\n{v}")
            sizes.append(v)
            colors.append(COLORS.get(level, COLORS["text_dim"]))

    if not sizes:
        ax.text(0.5, 0.5, "No data yet", ha="center", va="center",
                color=COLORS["text_dim"], fontsize=11, transform=ax.transAxes)
        ax.set_title("Risk Distribution", color=COLORS["text"], pad=10)
        plt.tight_layout()
        return fig

    wedges, texts = ax.pie(
        sizes, labels=None, colors=colors,
        wedgeprops=dict(width=0.5, edgecolor=COLORS["surface"], linewidth=2),
        startangle=90
    )
    legend = ax.legend(wedges, labels, loc="lower center", bbox_to_anchor=(0.5, -0.15),
                       ncol=3, fontsize=7, frameon=False,
                       labelcolor=COLORS["text"])
    ax.set_title("Risk Distribution", color=COLORS["text"], pad=8, fontsize=10)
    plt.tight_layout(pad=1.0)
    return fig


def create_entropy_histogram(entropies: list) -> Figure:
    """Histogram of entropy values."""
    fig, ax = plt.subplots(figsize=(5, 3), dpi=90)
    _apply_dark_style(fig, [ax])

    if not entropies:
        ax.text(0.5, 0.5, "No data yet", ha="center", va="center",
                color=COLORS["text_dim"], fontsize=11, transform=ax.transAxes)
        ax.set_title("Entropy Distribution", color=COLORS["text"], pad=10)
        plt.tight_layout()
        return fig

    ax.hist(entropies, bins=20, color=COLORS["accent2"], edgecolor=COLORS["border"],
            alpha=0.85, linewidth=0.5)
    ax.axvline(50, color=COLORS["yellow"], linestyle="--", linewidth=1, label="50-bit min")
    ax.axvline(70, color=COLORS["green"], linestyle="--", linewidth=1, label="70-bit target")
    ax.legend(fontsize=7, frameon=False, labelcolor=COLORS["text"])
    ax.set_xlabel("Entropy (bits)", fontsize=8)
    ax.set_ylabel("Count", fontsize=8)
    ax.set_title("Entropy Distribution", color=COLORS["text"], pad=10, fontsize=10)
    ax.yaxis.grid(True, color=COLORS["border"], linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    plt.tight_layout(pad=1.5)
    return fig


def create_char_usage_chart(char_usage: dict) -> Figure:
    """Horizontal bar chart of character type usage."""
    fig, ax = plt.subplots(figsize=(4.5, 3), dpi=90)
    _apply_dark_style(fig, [ax])

    categories = ["Uppercase", "Lowercase", "Numbers", "Special"]
    keys       = ["upper", "lower", "numbers", "special"]
    bar_colors = [COLORS["accent"], COLORS["green"], COLORS["yellow"], COLORS["orange"]]
    values     = [char_usage.get(k, 0) or 0 for k in keys]

    bars = ax.barh(categories, values, color=bar_colors,
                   edgecolor=COLORS["border"], linewidth=0.5, height=0.5)

    for bar, val in zip(bars, values):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                str(int(val)), va="center", ha="left", color=COLORS["text"], fontsize=8)

    ax.set_xlabel("Passwords using type", fontsize=8)
    ax.set_title("Character Usage", color=COLORS["text"], pad=10, fontsize=10)
    ax.xaxis.grid(True, color=COLORS["border"], linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    plt.tight_layout(pad=1.5)
    return fig


def create_trend_chart(trend_data: list) -> Figure:
    """Line chart of strength scores over recent analyses."""
    fig, ax = plt.subplots(figsize=(6, 2.8), dpi=90)
    _apply_dark_style(fig, [ax])

    if not trend_data:
        ax.text(0.5, 0.5, "No data yet", ha="center", va="center",
                color=COLORS["text_dim"], fontsize=11, transform=ax.transAxes)
        ax.set_title("Security Trend", color=COLORS["text"], pad=10)
        plt.tight_layout()
        return fig

    scores = [d["strength_score"] for d in trend_data]
    x = list(range(1, len(scores) + 1))

    ax.fill_between(x, scores, alpha=0.15, color=COLORS["accent"])
    ax.plot(x, scores, color=COLORS["accent"], linewidth=2, marker="o",
            markersize=4, markerfacecolor=COLORS["accent2"])
    ax.axhline(60, color=COLORS["yellow"], linestyle="--", linewidth=0.8, alpha=0.7)

    ax.set_xlabel("Recent Analyses", fontsize=8)
    ax.set_ylabel("Score", fontsize=8)
    ax.set_title("Security Score Trend", color=COLORS["text"], pad=10, fontsize=10)
    ax.set_ylim(0, 105)
    ax.yaxis.grid(True, color=COLORS["border"], linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    plt.tight_layout(pad=1.5)
    return fig


def embed_figure(fig: Figure, parent_frame):
    """Embed a matplotlib figure into a tkinter/CTk frame."""
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    canvas = FigureCanvasTkAgg(fig, master=parent_frame)
    canvas.draw()
    return canvas

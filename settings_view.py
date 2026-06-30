"""
Settings view — theme toggle, preferences, danger zone.
"""
import customtkinter as ctk
from ui.theme import get_theme, toggle_theme, is_dark
from database.db_manager import DatabaseManager


class SettingsView(ctk.CTkScrollableFrame):
    def __init__(self, parent, on_theme_change=None, **kwargs):
        t = get_theme()
        super().__init__(master=parent, fg_color=t["bg_primary"])
        self._on_theme_change = on_theme_change
        self._build()

    def _build(self):
        t = get_theme()

        ctk.CTkLabel(self, text="Settings",
                     font=("Consolas", 20, "bold"),
                     text_color=t["text_primary"]
                     ).pack(anchor="w", padx=20, pady=(16, 8))

        # ── Appearance ─────────────────────────────────────────────────────────
        self._section("Appearance", [
            self._theme_row,
        ])

        # ── Analysis ──────────────────────────────────────────────────────────
        self._section("Analysis Defaults", [
            self._default_length_row,
            self._auto_analyze_row,
        ])

        # ── Database ──────────────────────────────────────────────────────────
        self._section("Database & Storage", [
            self._db_stats_row,
            self._clear_history_row,
        ])

        # ── About ─────────────────────────────────────────────────────────────
        self._about_section()

    def _section(self, title: str, builders: list):
        t = get_theme()
        ctk.CTkLabel(self, text=title,
                     font=("Consolas", 11, "bold"),
                     text_color=t["text_secondary"]
                     ).pack(anchor="w", padx=22, pady=(8, 4))
        card = ctk.CTkFrame(self, corner_radius=12,
                             fg_color=t["bg_card"],
                             border_width=1, border_color=t["border"])
        card.pack(fill="x", padx=20, pady=(0, 8))
        for builder in builders:
            builder(card)
            ctk.CTkFrame(card, height=1, fg_color=t["border"]).pack(
                fill="x", padx=14)
        # Remove last divider
        children = card.winfo_children()
        if children:
            children[-1].destroy()

    def _theme_row(self, parent):
        t = get_theme()
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=12)
        ctk.CTkLabel(row, text="🎨  Theme Mode",
                     font=("Consolas", 10), text_color=t["text_primary"]
                     ).pack(side="left")
        self._theme_switch = ctk.CTkSwitch(
            row,
            text="Dark Mode",
            font=("Consolas", 10),
            text_color=t["text_primary"],
            button_color=t["accent"],
            progress_color=t["accent"],
            command=self._toggle_theme
        )
        self._theme_switch.pack(side="right")
        if is_dark():
            self._theme_switch.select()

    def _default_length_row(self, parent):
        t = get_theme()
        db = DatabaseManager()
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=12)
        ctk.CTkLabel(row, text="📏  Default Password Length",
                     font=("Consolas", 10), text_color=t["text_primary"]
                     ).pack(side="left")
        val = int(db.get_setting("default_password_length", "16"))
        self._len_var = ctk.IntVar(value=val)
        seg = ctk.CTkSegmentedButton(
            row,
            values=["8", "12", "16", "20", "24", "32"],
            variable=ctk.StringVar(value=str(val)),
            font=("Consolas", 10),
            selected_color=t["accent"],
            selected_hover_color=t["accent_hover"],
            unselected_color=t["bg_surface"],
            text_color=t["text_primary"],
            command=lambda v: db.set_setting("default_password_length", v)
        )
        seg.pack(side="right")

    def _auto_analyze_row(self, parent):
        t = get_theme()
        db = DatabaseManager()
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=12)
        ctk.CTkLabel(row, text="⚡  Auto-Analyze While Typing",
                     font=("Consolas", 10), text_color=t["text_primary"]
                     ).pack(side="left")
        val = db.get_setting("auto_analyze", "true") == "true"
        sw  = ctk.CTkSwitch(
            row, text="",
            button_color=t["accent"], progress_color=t["accent"],
            command=lambda: db.set_setting(
                "auto_analyze", "true" if sw.get() else "false")
        )
        sw.pack(side="right")
        if val:
            sw.select()

    def _db_stats_row(self, parent):
        t   = get_theme()
        db  = DatabaseManager()
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=12)
        total = db.get_total_analyzed()
        ctk.CTkLabel(
            row,
            text=f"📊  Total analyses stored: {total}  |  DB: password_analyzer.db",
            font=("Consolas", 9), text_color=t["text_secondary"]
        ).pack(side="left")

    def _clear_history_row(self, parent):
        t   = get_theme()
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=12)
        ctk.CTkLabel(row, text="🗑️  Clear Analysis History",
                     font=("Consolas", 10), text_color=t["text_primary"]
                     ).pack(side="left")
        ctk.CTkButton(
            row, text="Clear History", width=130, height=30,
            corner_radius=8, font=("Consolas", 9),
            fg_color=t["btn_danger"], hover_color="#cc2244",
            text_color="#ffffff",
            command=self._confirm_clear
        ).pack(side="right")

    def _confirm_clear(self):
        t = get_theme()
        dialog = ctk.CTkToplevel(self)
        dialog.title("Confirm Clear")
        dialog.geometry("360x160")
        dialog.resizable(False, False)
        dialog.configure(fg_color=get_theme()["bg_card"])
        dialog.grab_set()

        ctk.CTkLabel(dialog,
                     text="⚠️  Clear all analysis history?",
                     font=("Consolas", 12, "bold"),
                     text_color=t["critical"]
                     ).pack(pady=(20, 8))
        ctk.CTkLabel(dialog,
                     text="This cannot be undone.",
                     font=("Consolas", 9), text_color=t["text_secondary"]
                     ).pack()

        btn_row = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_row.pack(pady=16)
        ctk.CTkButton(
            btn_row, text="Cancel", width=100,
            fg_color=t["bg_surface"], text_color=t["text_primary"],
            command=dialog.destroy
        ).pack(side="left", padx=8)
        ctk.CTkButton(
            btn_row, text="Clear", width=100,
            fg_color=t["btn_danger"], text_color="#ffffff",
            command=lambda: [DatabaseManager().clear_history(), dialog.destroy()]
        ).pack(side="left", padx=8)

    def _about_section(self):
        t = get_theme()
        card = ctk.CTkFrame(self, corner_radius=12,
                             fg_color=t["bg_card"],
                             border_width=1, border_color=t["border"])
        card.pack(fill="x", padx=20, pady=(0, 20))

        ctk.CTkLabel(card, text="🔒 PassGuard Security Suite",
                     font=("Consolas", 13, "bold"),
                     text_color=t["accent"]).pack(pady=(16, 4))
        ctk.CTkLabel(card,
                     text="Version 1.0.0  |  Password Strength Analyzer & Security Intelligence Dashboard",
                     font=("Consolas", 9), text_color=t["text_secondary"]
                     ).pack()
        ctk.CTkLabel(card,
                     text="Built with Python • CustomTkinter • SQLite • Matplotlib • ReportLab • zxcvbn",
                     font=("Consolas", 8), text_color=t["text_dim"]
                     ).pack(pady=(4, 16))

    def _toggle_theme(self):
        new_theme = toggle_theme()
        if self._on_theme_change:
            self._on_theme_change(new_theme)

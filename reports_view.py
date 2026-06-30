"""
Security Reports view — list of generated PDF reports and analysis history.
"""
import os
import subprocess
import customtkinter as ctk
from ui.theme import get_theme
from database.db_manager import DatabaseManager


class ReportsView(ctk.CTkScrollableFrame):
    def __init__(self, parent, **kwargs):
        t = get_theme()
        super().__init__(master=parent, fg_color=t["bg_primary"])
        self._build()

    def _build(self):
        t = get_theme()

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(hdr, text="Security Reports",
                     font=("Consolas", 20, "bold"),
                     text_color=t["text_primary"]).pack(side="left")
        ctk.CTkButton(
            hdr, text="⟳ Refresh", width=100, height=30,
            font=("Consolas", 10), corner_radius=8,
            fg_color=t["bg_card"], hover_color=t["border"],
            text_color=t["accent"], border_width=1, border_color=t["border"],
            command=self.refresh
        ).pack(side="right")

        # ── PDF Reports ────────────────────────────────────────────────────────
        ctk.CTkLabel(self, text="Generated PDF Reports",
                     font=("Consolas", 12, "bold"),
                     text_color=t["text_secondary"]
                     ).pack(anchor="w", padx=22, pady=(8, 4))

        self._reports_frame = ctk.CTkFrame(self, corner_radius=12,
                                            fg_color=t["bg_card"],
                                            border_width=1, border_color=t["border"])
        self._reports_frame.pack(fill="x", padx=20, pady=(0, 12))

        # ── Analysis History ───────────────────────────────────────────────────
        ctk.CTkLabel(self, text="Analysis History",
                     font=("Consolas", 12, "bold"),
                     text_color=t["text_secondary"]
                     ).pack(anchor="w", padx=22, pady=(8, 4))

        self._history_frame = ctk.CTkFrame(self, corner_radius=12,
                                            fg_color=t["bg_card"],
                                            border_width=1, border_color=t["border"])
        self._history_frame.pack(fill="x", padx=20, pady=(0, 16))

        # Column headers
        self._build_history_header()
        self.refresh()

    def _build_history_header(self):
        t = get_theme()
        hdr = ctk.CTkFrame(self._history_frame,
                            fg_color=t["bg_surface"], corner_radius=0)
        hdr.pack(fill="x", padx=0, pady=(0, 0))
        cols = [("Password", 120), ("Score", 70), ("Risk", 90),
                ("Entropy", 90), ("Crack Time", 160), ("Date", 160)]
        for label, width in cols:
            ctk.CTkLabel(
                hdr, text=label, font=("Consolas", 9, "bold"),
                text_color=t["text_secondary"],
                width=width, anchor="w"
            ).pack(side="left", padx=8, pady=6)

    def refresh(self):
        t = get_theme()

        # PDF reports
        for w in self._reports_frame.winfo_children():
            w.destroy()
        db   = DatabaseManager()
        rpts = db.get_reports(limit=20)
        if not rpts:
            ctk.CTkLabel(self._reports_frame,
                         text="No reports generated yet. Analyze a password and export a PDF report.",
                         font=("Consolas", 9), text_color=t["text_dim"]
                         ).pack(padx=16, pady=16)
        else:
            for r in rpts:
                self._render_report_row(r)

        # History rows
        # Remove old rows (keep header)
        children = self._history_frame.winfo_children()
        for w in children[1:]:   # keep header at index 0
            w.destroy()

        history = db.get_analysis_history(limit=50)
        if not history:
            ctk.CTkLabel(self._history_frame,
                         text="No analysis history yet. Start analyzing passwords.",
                         font=("Consolas", 9), text_color=t["text_dim"]
                         ).pack(padx=16, pady=16)
        else:
            RISK_COLORS = {
                "Critical": "#ff3860", "High": "#ff8c00",
                "Medium": "#ffd700",   "Low": "#00d4ff", "Safe": "#00ff88"
            }
            for i, row in enumerate(history):
                bg = t["bg_card"] if i % 2 == 0 else t["bg_surface"]
                r_frame = ctk.CTkFrame(self._history_frame,
                                       fg_color=bg, corner_radius=0)
                r_frame.pack(fill="x")
                risk   = row.get("risk_level", "Unknown")
                color  = RISK_COLORS.get(risk, t["text_secondary"])
                score  = row.get("strength_score", 0)
                fields = [
                    (row.get("password_masked", "****"), 120, t["accent"]),
                    (str(score),                         70,  color),
                    (risk,                               90,  color),
                    (f"{row.get('entropy_bits',0):.1f} b", 90, t["text_primary"]),
                    (row.get("crack_time_display","—"),  160, t["text_secondary"]),
                    (row.get("analyzed_at","")[:16],     160, t["text_dim"]),
                ]
                for text, width, fg in fields:
                    ctk.CTkLabel(
                        r_frame, text=text, font=("Consolas", 9),
                        text_color=fg, width=width, anchor="w"
                    ).pack(side="left", padx=8, pady=5)

    def _render_report_row(self, r: dict):
        t = get_theme()
        row = ctk.CTkFrame(self._reports_frame,
                            fg_color=t["bg_surface"], corner_radius=8)
        row.pack(fill="x", padx=10, pady=4)

        ctk.CTkLabel(
            row, text=f"📄  {r.get('report_title', 'Report')}",
            font=("Consolas", 10), text_color=t["text_primary"],
            anchor="w"
        ).pack(side="left", padx=12, pady=8)

        ctk.CTkLabel(
            row, text=r.get("created_at", "")[:16],
            font=("Consolas", 8), text_color=t["text_dim"]
        ).pack(side="left", padx=8)

        pdf_path = r.get("pdf_path", "")
        if pdf_path and os.path.exists(pdf_path):
            ctk.CTkButton(
                row, text="Open PDF", width=90, height=26,
                corner_radius=6, font=("Consolas", 9),
                fg_color=t["accent"], hover_color=t["accent_hover"],
                text_color=t["bg_primary"],
                command=lambda p=pdf_path: self._open_file(p)
            ).pack(side="right", padx=10)

    @staticmethod
    def _open_file(path: str):
        try:
            os.startfile(path)
        except Exception:
            try:
                subprocess.Popen(["xdg-open", path])
            except Exception:
                pass

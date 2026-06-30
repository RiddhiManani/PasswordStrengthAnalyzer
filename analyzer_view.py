"""
Password Analyzer view — real-time analysis with full metrics display.
"""
import customtkinter as ctk
import tkinter as tk
from ui.theme import get_theme, risk_to_color, RISK_ICONS
from ui.components.gauge import CircularGauge, StrengthBar, EntropyRing
from core.analyzer import analyze_password
from database.db_manager import DatabaseManager


class AnalyzerView(ctk.CTkScrollableFrame):
    def __init__(self, parent, **kwargs):
        t = get_theme()
        super().__init__(master=parent, fg_color=t["bg_primary"])
        self._last_result = None
        self._show_pass   = False
        self._after_id    = None
        self._build()

    def _build(self):
        t = get_theme()

        # ── Page header ────────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(
            hdr, text="🔍  Password Analyzer",
            font=("Consolas", 20, "bold"),
            text_color=t["text_primary"]
        ).pack(side="left")

        # ── Input card ─────────────────────────────────────────────────────────
        inp_card = ctk.CTkFrame(
            self, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        inp_card.pack(fill="x", padx=20, pady=(8, 0))

        ctk.CTkLabel(
            inp_card, text="Enter Password to Analyze",
            font=("Consolas", 11, "bold"),
            text_color=t["text_secondary"]
        ).pack(anchor="w", padx=16, pady=(12, 4))

        inp_row = ctk.CTkFrame(inp_card, fg_color="transparent")
        inp_row.pack(fill="x", padx=16, pady=(0, 12))

        # Use a plain StringVar — trace fires on every keystroke
        self._pass_var = tk.StringVar()
        self._pass_var.trace_add("write", self._on_type)

        self._entry = ctk.CTkEntry(
            inp_row,
            textvariable=self._pass_var,
            placeholder_text="Type or paste your password here…",
            show="●",
            font=("Consolas", 13),
            height=44,
            corner_radius=8,
            fg_color=t["bg_input"],
            border_color=t["border"],
            text_color=t["text_primary"],
        )
        self._entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self._eye_btn = ctk.CTkButton(
            inp_row, text="👁", width=44, height=44,
            corner_radius=8, font=("Consolas", 16),
            fg_color=t["bg_surface"], hover_color=t["border"],
            text_color=t["text_primary"],
            command=self._toggle_show
        )
        self._eye_btn.pack(side="left", padx=(0, 8))

        self._analyze_btn = ctk.CTkButton(
            inp_row, text="⚡  Analyze", width=120, height=44,
            corner_radius=8, font=("Consolas", 11, "bold"),
            fg_color=t["accent"], hover_color=t["accent_hover"],
            text_color=t["bg_primary"],
            command=self._run_analysis
        )
        self._analyze_btn.pack(side="left")

        # ── Clear button ───────────────────────────────────────────────────────
        self._clear_btn = ctk.CTkButton(
            inp_row, text="✕", width=44, height=44,
            corner_radius=8, font=("Consolas", 14),
            fg_color=t["bg_surface"], hover_color=t["btn_danger"],
            text_color=t["text_secondary"],
            command=self._clear
        )
        self._clear_btn.pack(side="left", padx=(8, 0))

        # ── Metrics row ────────────────────────────────────────────────────────
        metrics = ctk.CTkFrame(self, fg_color="transparent")
        metrics.pack(fill="x", padx=20, pady=12)
        metrics.columnconfigure(0, weight=1)
        metrics.columnconfigure(1, weight=1)
        metrics.columnconfigure(2, weight=1)

        # --- Score gauge ---
        score_card = ctk.CTkFrame(
            metrics, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        score_card.grid(row=0, column=0, padx=(0, 6), sticky="nsew")
        ctk.CTkLabel(
            score_card, text="STRENGTH SCORE",
            font=("Consolas", 9), text_color=t["text_secondary"]
        ).pack(pady=(12, 0))
        self._gauge = CircularGauge(score_card, size=150)
        self._gauge.pack(padx=20, pady=(4, 12))

        # --- Entropy ring ---
        ent_card = ctk.CTkFrame(
            metrics, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        ent_card.grid(row=0, column=1, padx=6, sticky="nsew")
        ctk.CTkLabel(
            ent_card, text="ENTROPY METER",
            font=("Consolas", 9), text_color=t["text_secondary"]
        ).pack(pady=(12, 0))
        self._entropy_ring = EntropyRing(ent_card, size=120)
        self._entropy_ring.pack(pady=(4, 0))
        self._crack_label = ctk.CTkLabel(
            ent_card, text="Crack time: —",
            font=("Consolas", 9), text_color=t["text_secondary"]
        )
        self._crack_label.pack(pady=(6, 12))

        # --- Risk card ---
        risk_card = ctk.CTkFrame(
            metrics, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        risk_card.grid(row=0, column=2, padx=(6, 0), sticky="nsew")
        ctk.CTkLabel(
            risk_card, text="RISK LEVEL",
            font=("Consolas", 9), text_color=t["text_secondary"]
        ).pack(pady=(12, 0))
        self._risk_icon_lbl = ctk.CTkLabel(
            risk_card, text="❓", font=("Consolas", 40)
        )
        self._risk_icon_lbl.pack(pady=(4, 0))
        self._risk_label = ctk.CTkLabel(
            risk_card, text="—",
            font=("Consolas", 14, "bold"),
            text_color=t["text_secondary"]
        )
        self._risk_label.pack()
        ctk.CTkLabel(
            risk_card, text="COMPLEXITY",
            font=("Consolas", 8), text_color=t["text_dim"]
        ).pack(pady=(10, 0))
        self._complexity_label = ctk.CTkLabel(
            risk_card, text="—",
            font=("Consolas", 10), text_color=t["text_secondary"]
        )
        self._complexity_label.pack(pady=(0, 12))

        # ── Strength bar card ──────────────────────────────────────────────────
        bar_card = ctk.CTkFrame(
            self, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        bar_card.pack(fill="x", padx=20, pady=(0, 8))

        bar_inner = ctk.CTkFrame(bar_card, fg_color="transparent")
        bar_inner.pack(fill="x", padx=16, pady=12)

        top_row = ctk.CTkFrame(bar_inner, fg_color="transparent")
        top_row.pack(fill="x")
        ctk.CTkLabel(
            top_row, text="PASSWORD STRENGTH",
            font=("Consolas", 9), text_color=t["text_secondary"]
        ).pack(side="left")
        self._score_pct = ctk.CTkLabel(
            top_row, text="— / 100",
            font=("Consolas", 9, "bold"),
            text_color=t["accent"]
        )
        self._score_pct.pack(side="right")

        # StrengthBar is a tk.Canvas — pack it with fill="x"
        self._strength_bar = StrengthBar(bar_inner, width=600, height=18)
        self._strength_bar.pack(fill="x", expand=True, pady=(6, 0))

        # Stats row under bar
        stats_row = ctk.CTkFrame(bar_inner, fg_color="transparent")
        stats_row.pack(fill="x", pady=(6, 0))
        self._length_lbl = ctk.CTkLabel(
            stats_row, text="Length: —",
            font=("Consolas", 8), text_color=t["text_dim"]
        )
        self._length_lbl.pack(side="left")
        self._unique_lbl = ctk.CTkLabel(
            stats_row, text="Unique chars: —",
            font=("Consolas", 8), text_color=t["text_dim"]
        )
        self._unique_lbl.pack(side="left", padx=16)
        self._charset_lbl = ctk.CTkLabel(
            stats_row, text="Charset: —",
            font=("Consolas", 8), text_color=t["text_dim"]
        )
        self._charset_lbl.pack(side="left")

        # ── Security Checklist ─────────────────────────────────────────────────
        check_card = ctk.CTkFrame(
            self, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        check_card.pack(fill="x", padx=20, pady=(0, 8))
        ctk.CTkLabel(
            check_card, text="Security Checklist",
            font=("Consolas", 11, "bold"),
            text_color=t["text_primary"]
        ).pack(anchor="w", padx=16, pady=(12, 6))
        self._checklist_frame = ctk.CTkFrame(check_card, fg_color="transparent")
        self._checklist_frame.pack(fill="x", padx=12, pady=(0, 12))

        # ── Recommendations ────────────────────────────────────────────────────
        rec_card = ctk.CTkFrame(
            self, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        rec_card.pack(fill="x", padx=20, pady=(0, 8))
        ctk.CTkLabel(
            rec_card, text="Security Recommendations",
            font=("Consolas", 11, "bold"),
            text_color=t["text_primary"]
        ).pack(anchor="w", padx=16, pady=(12, 6))
        self._recs_frame = ctk.CTkFrame(rec_card, fg_color="transparent")
        self._recs_frame.pack(fill="x", padx=16, pady=(0, 12))

        # ── Action buttons ─────────────────────────────────────────────────────
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=20, pady=(0, 20))

        self._save_btn = ctk.CTkButton(
            btns, text="💾  Save to History", width=170, height=38,
            corner_radius=8, font=("Consolas", 10),
            fg_color=t["accent2"], hover_color=t["accent2_hover"],
            text_color="#ffffff",
            command=self._save_analysis
        )
        self._save_btn.pack(side="left", padx=(0, 10))

        self._report_btn = ctk.CTkButton(
            btns, text="📄  Export PDF Report", width=190, height=38,
            corner_radius=8, font=("Consolas", 10),
            fg_color=t["bg_card"], hover_color=t["border"],
            text_color=t["text_primary"],
            border_width=1, border_color=t["border"],
            command=self._export_report
        )
        self._report_btn.pack(side="left")

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _toggle_show(self):
        self._show_pass = not self._show_pass
        self._entry.configure(show="" if self._show_pass else "●")
        self._eye_btn.configure(text="🙈" if self._show_pass else "👁")

    def _clear(self):
        self._pass_var.set("")
        self._entry.delete(0, "end")

    def _on_type(self, *_):
        """Debounce: analyze 300ms after user stops typing."""
        if self._after_id:
            self.after_cancel(self._after_id)
        pw = self._pass_var.get()
        if pw:
            self._after_id = self.after(300, lambda: self._run_analysis())
        else:
            self._reset_ui()

    def _run_analysis(self):
        pw = self._pass_var.get()
        if not pw:
            return
        try:
            result = analyze_password(pw)
            self._last_result = result
            self._update_ui(result)
        except Exception as e:
            print(f"[Analyzer] Error: {e}")

    def _reset_ui(self):
        self._gauge.set_score(0, animate=False)
        self._strength_bar.set_score(0, animate=False)
        self._entropy_ring.set_entropy(0.0, animate=False)
        self._score_pct.configure(text="— / 100")
        self._crack_label.configure(text="Crack time: —")
        self._risk_icon_lbl.configure(text="❓")
        self._risk_label.configure(text="—")
        self._complexity_label.configure(text="—")
        self._length_lbl.configure(text="Length: —")
        self._unique_lbl.configure(text="Unique chars: —")
        self._charset_lbl.configure(text="Charset: —")
        for w in self._checklist_frame.winfo_children():
            w.destroy()
        for w in self._recs_frame.winfo_children():
            w.destroy()

    def _update_ui(self, r: dict):
        t     = get_theme()
        score = r["strength_score"]
        risk  = r["risk_level"]
        color = risk_to_color(risk)
        icon  = RISK_ICONS.get(risk, "❓")

        # Animated gauges
        self._gauge.set_score(score)
        self._strength_bar.set_score(score)
        self._score_pct.configure(text=f"{score} / 100", text_color=color)

        # Entropy
        self._entropy_ring.set_entropy(r["entropy_bits"])
        self._crack_label.configure(text=f"⏱  {r['crack_time_display']}")

        # Risk
        self._risk_icon_lbl.configure(text=icon)
        self._risk_label.configure(text=risk, text_color=color)
        self._complexity_label.configure(text=r.get("complexity_rating", "—"))

        # Stats row
        from core.patterns import get_charset_size
        cs = get_charset_size(self._pass_var.get())
        self._length_lbl.configure(text=f"Length: {r['length']} chars")
        self._unique_lbl.configure(text=f"Unique: {r['unique_chars']}")
        self._charset_lbl.configure(text=f"Charset size: {cs}")

        # Checklist grid (3 columns)
        for w in self._checklist_frame.winfo_children():
            w.destroy()
        checklist = r.get("checklist", [])
        cols = 3
        for col_i in range(cols):
            self._checklist_frame.columnconfigure(col_i, weight=1)
        for idx, item in enumerate(checklist):
            row_i = idx // cols
            col_i = idx % cols
            passed = item["passed"]
            mark   = "✅" if passed else "❌"
            fg     = t["safe"] if passed else t["critical"]
            ctk.CTkLabel(
                self._checklist_frame,
                text=f"{mark}  {item['label']}",
                font=("Consolas", 9),
                text_color=fg,
                anchor="w"
            ).grid(row=row_i, column=col_i, sticky="w", padx=8, pady=3)

        # Recommendations
        for w in self._recs_frame.winfo_children():
            w.destroy()
        recs = r.get("recommendations", [])
        if recs:
            for rec in recs:
                ctk.CTkLabel(
                    self._recs_frame,
                    text=rec,
                    font=("Consolas", 9),
                    text_color=t["text_primary"],
                    anchor="w",
                    wraplength=760,
                    justify="left"
                ).pack(anchor="w", pady=2, fill="x")
        else:
            ctk.CTkLabel(
                self._recs_frame,
                text="✅  This password meets all security criteria.",
                font=("Consolas", 9),
                text_color=t["safe"]
            ).pack(anchor="w")

    def _save_analysis(self):
        if not self._last_result:
            return
        try:
            db = DatabaseManager()
            db.save_analysis(self._last_result)
            self._save_btn.configure(text="✅  Saved!")
            self.after(2000, lambda: self._save_btn.configure(text="💾  Save to History"))
        except Exception as e:
            print(f"[Analyzer] Save error: {e}")

    def _export_report(self):
        if not self._last_result:
            return
        try:
            from reports.pdf_generator import generate_analysis_report
            path = generate_analysis_report(self._last_result)
            if path:
                self._report_btn.configure(text="✅  Saved!")
                self.after(2500, lambda: self._report_btn.configure(
                    text="📄  Export PDF Report"))
                db = DatabaseManager()
                db.save_report({
                    "report_title": f"Analysis — {self._last_result.get('password_masked','****')}",
                    "report_type": "Full",
                    "pdf_path": path,
                })
        except Exception as e:
            print(f"[Analyzer] Report error: {e}")

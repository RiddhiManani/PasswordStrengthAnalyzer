"""
Password Generator view — 4 tiers with configurable options and live preview.
"""
import tkinter as tk
import customtkinter as ctk
from ui.theme import get_theme, risk_to_color
from ui.components.gauge import StrengthBar
from core.generator import generate_password, generate_memorable_password, TIER_CONFIG
from core.analyzer import analyze_password
from database.db_manager import DatabaseManager


class GeneratorView(ctk.CTkScrollableFrame):
    def __init__(self, parent, **kwargs):
        t = get_theme()
        super().__init__(master=parent, fg_color=t["bg_primary"])
        self._current_pw  = ""
        self._tier        = "Strong"
        self._length      = tk.IntVar(value=16)
        self._use_symbols = tk.BooleanVar(value=True)
        self._use_numbers = tk.BooleanVar(value=True)
        self._use_upper   = tk.BooleanVar(value=True)
        self._use_lower   = tk.BooleanVar(value=True)
        self._exclude_amb = tk.BooleanVar(value=False)
        self._tier_frames = {}   # tier -> (outer_frame, color)
        self._build()

    def _build(self):
        t = get_theme()

        # ── Header ─────────────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(
            hdr, text="⚙  Password Generator",
            font=("Consolas", 20, "bold"),
            text_color=t["text_primary"]
        ).pack(side="left")

        # ── Tier Selector ──────────────────────────────────────────────────────
        tier_card = ctk.CTkFrame(
            self, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        tier_card.pack(fill="x", padx=20, pady=(8, 0))

        ctk.CTkLabel(
            tier_card, text="Security Tier",
            font=("Consolas", 11, "bold"),
            text_color=t["text_secondary"]
        ).pack(anchor="w", padx=16, pady=(12, 6))

        tier_row = ctk.CTkFrame(tier_card, fg_color="transparent")
        tier_row.pack(fill="x", padx=12, pady=(0, 14))

        TIER_META = {
            "Weak":       (t["critical"],  "6–8 chars\nLower only"),
            "Medium":     (t["medium"],    "10–12 chars\nUpper + digits"),
            "Strong":     (t["low"],       "14–18 chars\nAll char types"),
            "Enterprise": (t["safe"],      "20–32 chars\nMax security"),
        }

        for tier, (color, desc) in TIER_META.items():
            outer = ctk.CTkFrame(
                tier_row, corner_radius=10,
                fg_color=t["bg_surface"],
                border_width=2, border_color=t["border"]
            )
            outer.pack(side="left", expand=True, fill="x", padx=4)

            ctk.CTkLabel(
                outer, text=tier,
                font=("Consolas", 12, "bold"),
                text_color=color
            ).pack(pady=(10, 2))

            ctk.CTkLabel(
                outer, text=desc,
                font=("Consolas", 8),
                text_color=t["text_dim"],
                justify="center"
            ).pack(pady=(0, 6))

            ctk.CTkButton(
                outer, text="Select",
                width=90, height=28,
                corner_radius=6, font=("Consolas", 9),
                fg_color=t["bg_card"],
                hover_color=color,
                text_color=color,
                border_width=1, border_color=color,
                command=lambda ti=tier, c=color, fr=outer: self._select_tier(ti, c, fr)
            ).pack(pady=(0, 10))

            self._tier_frames[tier] = (outer, color)

        # ── Options ────────────────────────────────────────────────────────────
        opts_card = ctk.CTkFrame(
            self, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        opts_card.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(
            opts_card, text="Generation Options",
            font=("Consolas", 11, "bold"),
            text_color=t["text_secondary"]
        ).pack(anchor="w", padx=16, pady=(12, 6))

        opts_inner = ctk.CTkFrame(opts_card, fg_color="transparent")
        opts_inner.pack(fill="x", padx=16, pady=(0, 14))

        # Length row
        len_row = ctk.CTkFrame(opts_inner, fg_color="transparent")
        len_row.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            len_row, text="Length:",
            font=("Consolas", 10), text_color=t["text_primary"],
            width=70, anchor="w"
        ).pack(side="left")

        self._len_label = ctk.CTkLabel(
            len_row, text="16",
            font=("Consolas", 11, "bold"),
            text_color=t["accent"], width=40
        )
        self._len_label.pack(side="right")

        self._slider = ctk.CTkSlider(
            len_row, from_=4, to=64,
            number_of_steps=60,
            variable=self._length,
            command=self._on_slider,
            button_color=t["accent"],
            progress_color=t["accent"],
            fg_color=t["border"]
        )
        self._slider.pack(side="left", fill="x", expand=True, padx=10)

        # Checkboxes
        chk_row = ctk.CTkFrame(opts_inner, fg_color="transparent")
        chk_row.pack(fill="x")
        checks = [
            ("Uppercase  (A–Z)", self._use_upper),
            ("Lowercase  (a–z)", self._use_lower),
            ("Numbers   (0–9)",  self._use_numbers),
            ("Symbols  (!@#$%)", self._use_symbols),
            ("Exclude ambiguous chars", self._exclude_amb),
        ]
        for i, (label, var) in enumerate(checks):
            ctk.CTkCheckBox(
                chk_row, text=label, variable=var,
                font=("Consolas", 9),
                text_color=t["text_primary"],
                checkmark_color=t["bg_primary"],
                fg_color=t["accent"],
                hover_color=t["accent_hover"]
            ).grid(row=i // 3, column=i % 3, sticky="w", padx=14, pady=4)

        # ── Output card ────────────────────────────────────────────────────────
        out_card = ctk.CTkFrame(
            self, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        out_card.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkLabel(
            out_card, text="Generated Password",
            font=("Consolas", 11, "bold"),
            text_color=t["text_secondary"]
        ).pack(anchor="w", padx=16, pady=(12, 6))

        # Password display row
        pw_row = ctk.CTkFrame(out_card, fg_color="transparent")
        pw_row.pack(fill="x", padx=16, pady=(0, 8))

        # Use a StringVar + normal entry (not readonly) so it displays correctly
        self._pw_var = tk.StringVar()
        self._pw_display = ctk.CTkEntry(
            pw_row,
            textvariable=self._pw_var,
            font=("Courier New", 14),
            height=48, corner_radius=8,
            fg_color=t["bg_input"],
            border_color=t["accent"],
            border_width=2,
            text_color=t["accent"],
        )
        self._pw_display.pack(side="left", fill="x", expand=True, padx=(0, 8))

        # Copy button
        self._copy_btn = ctk.CTkButton(
            pw_row, text="📋", width=48, height=48,
            corner_radius=8, font=("Consolas", 18),
            fg_color=t["bg_surface"], hover_color=t["border"],
            text_color=t["text_primary"],
            command=self._copy_password
        )
        self._copy_btn.pack(side="left", padx=(0, 8))

        # Generate button
        self._gen_btn = ctk.CTkButton(
            pw_row, text="⚡  Generate",
            width=130, height=48,
            corner_radius=8, font=("Consolas", 11, "bold"),
            fg_color=t["safe"], hover_color="#00cc70",
            text_color="#0d1117",
            command=self._generate
        )
        self._gen_btn.pack(side="left")

        # Strength bar row
        str_row = ctk.CTkFrame(out_card, fg_color="transparent")
        str_row.pack(fill="x", padx=16, pady=(0, 6))
        ctk.CTkLabel(
            str_row, text="Strength:",
            font=("Consolas", 9), text_color=t["text_secondary"]
        ).pack(side="left", padx=(0, 8))
        self._gen_bar = StrengthBar(str_row, width=280, height=14)
        self._gen_bar.pack(side="left")
        self._gen_score_lbl = ctk.CTkLabel(
            str_row, text="—/100",
            font=("Consolas", 9, "bold"),
            text_color=t["text_secondary"]
        )
        self._gen_score_lbl.pack(side="left", padx=(10, 0))
        self._gen_entropy_lbl = ctk.CTkLabel(
            str_row, text="",
            font=("Consolas", 9), text_color=t["text_dim"]
        )
        self._gen_entropy_lbl.pack(side="left", padx=(10, 0))

        # Extra buttons row
        extra_row = ctk.CTkFrame(out_card, fg_color="transparent")
        extra_row.pack(fill="x", padx=16, pady=(0, 14))

        ctk.CTkButton(
            extra_row, text="🎲  Memorable Passphrase",
            width=210, height=36, corner_radius=8,
            font=("Consolas", 10),
            fg_color=t["accent2"], hover_color=t["accent2_hover"],
            text_color="#ffffff",
            command=self._gen_memorable
        ).pack(side="left", padx=(0, 10))

        self._save_btn = ctk.CTkButton(
            extra_row, text="💾  Save Password",
            width=160, height=36, corner_radius=8,
            font=("Consolas", 10),
            fg_color=t["bg_surface"], hover_color=t["border"],
            text_color=t["text_primary"],
            border_width=1, border_color=t["border"],
            command=self._save_password
        )
        self._save_btn.pack(side="left")

        # ── Batch Generator ────────────────────────────────────────────────────
        batch_card = ctk.CTkFrame(
            self, corner_radius=12, fg_color=t["bg_card"],
            border_width=1, border_color=t["border"]
        )
        batch_card.pack(fill="x", padx=20, pady=(0, 20))

        batch_hdr = ctk.CTkFrame(batch_card, fg_color="transparent")
        batch_hdr.pack(fill="x", padx=16, pady=(12, 6))
        ctk.CTkLabel(
            batch_hdr, text="Batch Generator",
            font=("Consolas", 11, "bold"),
            text_color=t["text_secondary"]
        ).pack(side="left")
        ctk.CTkButton(
            batch_hdr, text="⚡  Generate 5",
            width=120, height=32,
            corner_radius=8, font=("Consolas", 9, "bold"),
            fg_color=t["accent"], hover_color=t["accent_hover"],
            text_color=t["bg_primary"],
            command=self._gen_batch
        ).pack(side="right")

        self._batch_frame = ctk.CTkFrame(batch_card, fg_color="transparent")
        self._batch_frame.pack(fill="x", padx=12, pady=(0, 12))

        # Activate "Strong" by default
        self._select_tier("Strong", t["low"], self._tier_frames["Strong"][0])

    # ── Logic ──────────────────────────────────────────────────────────────────

    def _select_tier(self, tier: str, color: str, frame):
        t = get_theme()
        # Reset all
        for ti, (fr, col) in self._tier_frames.items():
            fr.configure(border_color=t["border"])
        # Highlight selected
        frame.configure(border_color=color)
        self._tier = tier
        # Set default length
        cfg = TIER_CONFIG[tier]
        default_len = (cfg["length"][0] + cfg["length"][1]) // 2
        self._length.set(default_len)
        self._len_label.configure(text=str(default_len))

    def _on_slider(self, val):
        self._len_label.configure(text=str(int(float(val))))

    def _generate(self):
        try:
            pw = generate_password(
                tier=self._tier,
                length=int(self._length.get()),
                use_upper=self._use_upper.get(),
                use_lower=self._use_lower.get(),
                use_digits=self._use_numbers.get(),
                use_special=self._use_symbols.get(),
                exclude_ambiguous=self._exclude_amb.get()
            )
            self._set_output(pw)
        except Exception as e:
            print(f"[Generator] generate error: {e}")

    def _gen_memorable(self):
        try:
            pw = generate_memorable_password(word_count=4)
            self._set_output(pw)
        except Exception as e:
            print(f"[Generator] memorable error: {e}")

    def _set_output(self, pw: str):
        self._current_pw = pw
        # Set the StringVar — this updates the CTkEntry directly
        self._pw_var.set(pw)

        # Analyze and update strength bar
        try:
            result = analyze_password(pw)
            score  = result["strength_score"]
            color  = risk_to_color(result["risk_level"])
            self._gen_bar.set_score(score)
            self._gen_score_lbl.configure(text=f"{score}/100", text_color=color)
            self._gen_entropy_lbl.configure(
                text=f"| Entropy: {result['entropy_bits']:.1f} bits"
            )
        except Exception as e:
            print(f"[Generator] analyze error: {e}")

    def _copy_password(self):
        if not self._current_pw:
            return
        self.clipboard_clear()
        self.clipboard_append(self._current_pw)
        self._copy_btn.configure(text="✅")
        self.after(1500, lambda: self._copy_btn.configure(text="📋"))

    def _save_password(self):
        if not self._current_pw:
            return
        try:
            db  = DatabaseManager()
            res = analyze_password(self._current_pw)
            db.save_generated_password({
                "password_hash":   res["password_hash"],
                "password_masked": res["password_masked"],
                "tier":            self._tier,
                "length":          len(self._current_pw),
                "strength_score":  res["strength_score"],
            })
            self._save_btn.configure(text="✅  Saved!")
            self.after(2000, lambda: self._save_btn.configure(text="💾  Save Password"))
        except Exception as e:
            print(f"[Generator] save error: {e}")

    def _gen_batch(self):
        t = get_theme()
        for w in self._batch_frame.winfo_children():
            w.destroy()
        try:
            for _ in range(5):
                pw = generate_password(
                    tier=self._tier,
                    length=int(self._length.get()),
                    use_upper=self._use_upper.get(),
                    use_lower=self._use_lower.get(),
                    use_digits=self._use_numbers.get(),
                    use_special=self._use_symbols.get(),
                )
                res   = analyze_password(pw)
                color = risk_to_color(res["risk_level"])
                score = res["strength_score"]

                row = ctk.CTkFrame(
                    self._batch_frame,
                    fg_color=t["bg_surface"],
                    corner_radius=6
                )
                row.pack(fill="x", pady=2)

                ctk.CTkLabel(
                    row, text=pw,
                    font=("Courier New", 11),
                    text_color=t["accent"],
                    anchor="w"
                ).pack(side="left", padx=12, pady=8)

                ctk.CTkLabel(
                    row, text=f"{score}/100  {res['risk_level']}",
                    font=("Consolas", 9, "bold"),
                    text_color=color
                ).pack(side="right", padx=12)

                # Copy button per row
                ctk.CTkButton(
                    row, text="📋", width=30, height=28,
                    corner_radius=6, font=("Consolas", 10),
                    fg_color="transparent", hover_color=t["border"],
                    text_color=t["text_secondary"],
                    command=lambda p=pw: [
                        self.clipboard_clear(),
                        self.clipboard_append(p)
                    ]
                ).pack(side="right", padx=4)

        except Exception as e:
            print(f"[Generator] batch error: {e}")

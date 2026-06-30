"""
Wordlist Generator view.
"""
import os
import tkinter as tk
import customtkinter as ctk
from ui.theme import get_theme
from core.wordlist import WordlistGenerator
from database.db_manager import DatabaseManager


class WordlistView(ctk.CTkScrollableFrame):
    def __init__(self, parent, **kwargs):
        t = get_theme()
        super().__init__(master=parent, fg_color=t["bg_primary"])
        self._words = []
        self._build()

    def _build(self):
        t = get_theme()

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(hdr, text="Wordlist Generator",
                     font=("Consolas", 20, "bold"),
                     text_color=t["text_primary"]).pack(side="left")

        # ── Info banner ────────────────────────────────────────────────────────
        banner = ctk.CTkFrame(self, corner_radius=10,
                               fg_color="#1c2840",
                               border_width=1, border_color="#2d4a6e")
        banner.pack(fill="x", padx=20, pady=(0, 8))
        ctk.CTkLabel(
            banner,
            text="ℹ️  Generate targeted wordlists from personal information for security auditing & penetration testing.",
            font=("Consolas", 9), text_color="#7ab4f5",
            anchor="w", wraplength=800
        ).pack(anchor="w", padx=14, pady=8)

        # ── Input form ─────────────────────────────────────────────────────────
        form_card = ctk.CTkFrame(self, corner_radius=12,
                                  fg_color=t["bg_card"],
                                  border_width=1, border_color=t["border"])
        form_card.pack(fill="x", padx=20, pady=(0, 8))
        ctk.CTkLabel(form_card, text="Personal Information Inputs",
                     font=("Consolas", 11, "bold"),
                     text_color=t["text_secondary"]
                     ).pack(anchor="w", padx=16, pady=(12, 6))

        fields_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        fields_frame.pack(fill="x", padx=16, pady=(0, 12))
        fields_frame.columnconfigure((0, 1), weight=1)

        self._fields = {}
        field_defs = [
            ("name",       "Full Name",         "e.g. John Smith"),
            ("birth_date", "Birth Date",        "e.g. 15061990"),
            ("pet_name",   "Pet Name",          "e.g. Buddy"),
            ("fav_number", "Favourite Number",  "e.g. 7"),
        ]
        for i, (key, label, placeholder) in enumerate(field_defs):
            col = i % 2
            row = i // 2
            frame = ctk.CTkFrame(fields_frame, fg_color="transparent")
            frame.grid(row=row, column=col, padx=8, pady=4, sticky="ew")
            ctk.CTkLabel(frame, text=label, font=("Consolas", 9),
                         text_color=t["text_secondary"], anchor="w").pack(anchor="w")
            entry = ctk.CTkEntry(
                frame, placeholder_text=placeholder,
                height=36, corner_radius=8,
                fg_color=t["bg_input"],
                border_color=t["border"],
                text_color=t["text_primary"],
                font=("Consolas", 10)
            )
            entry.pack(fill="x")
            self._fields[key] = entry

        # Keywords
        ctk.CTkLabel(fields_frame, text="Custom Keywords (comma separated)",
                     font=("Consolas", 9), text_color=t["text_secondary"],
                     anchor="w").grid(row=2, column=0, columnspan=2,
                                       padx=8, pady=(8, 0), sticky="w")
        self._keywords_entry = ctk.CTkEntry(
            fields_frame, placeholder_text="e.g. football,guitar,london",
            height=36, corner_radius=8,
            fg_color=t["bg_input"], border_color=t["border"],
            text_color=t["text_primary"], font=("Consolas", 10)
        )
        self._keywords_entry.grid(row=3, column=0, columnspan=2,
                                   padx=8, pady=4, sticky="ew")

        # Session name
        ctk.CTkLabel(fields_frame, text="Session Name",
                     font=("Consolas", 9), text_color=t["text_secondary"],
                     anchor="w").grid(row=4, column=0, padx=8, pady=(8, 0), sticky="w")
        self._session_entry = ctk.CTkEntry(
            fields_frame, placeholder_text="e.g. Target_001",
            height=36, corner_radius=8,
            fg_color=t["bg_input"], border_color=t["border"],
            text_color=t["text_primary"], font=("Consolas", 10)
        )
        self._session_entry.grid(row=5, column=0, padx=8, pady=4, sticky="ew")

        # Generate button
        self._gen_btn = ctk.CTkButton(
            fields_frame, text="⚡ Generate Wordlist",
            width=180, height=36, corner_radius=8,
            font=("Consolas", 10, "bold"),
            fg_color=t["accent"], hover_color=t["accent_hover"],
            text_color=t["bg_primary"],
            command=self._generate
        )
        self._gen_btn.grid(row=5, column=1, padx=8, pady=4, sticky="e")

        # ── Stats row ──────────────────────────────────────────────────────────
        stats_row = ctk.CTkFrame(self, fg_color="transparent")
        stats_row.pack(fill="x", padx=20, pady=(0, 8))
        self._stats_label = ctk.CTkLabel(
            stats_row, text="Words generated: 0",
            font=("Consolas", 10), text_color=t["text_secondary"])
        self._stats_label.pack(side="left")

        # Export buttons
        ctk.CTkButton(
            stats_row, text="📥 Export TXT",
            width=120, height=32, corner_radius=8,
            font=("Consolas", 9),
            fg_color=t["accent2"], hover_color=t["accent2_hover"],
            text_color="#ffffff",
            command=lambda: self._export("txt")
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            stats_row, text="📊 Export CSV",
            width=120, height=32, corner_radius=8,
            font=("Consolas", 9),
            fg_color=t["bg_card"], hover_color=t["border"],
            text_color=t["text_primary"],
            border_width=1, border_color=t["border"],
            command=lambda: self._export("csv")
        ).pack(side="right")

        # ── Preview list ───────────────────────────────────────────────────────
        preview_card = ctk.CTkFrame(self, corner_radius=12,
                                     fg_color=t["bg_card"],
                                     border_width=1, border_color=t["border"])
        preview_card.pack(fill="both", padx=20, pady=(0, 16), expand=True)

        ctk.CTkLabel(preview_card, text="Preview (first 100 entries)",
                     font=("Consolas", 10, "bold"),
                     text_color=t["text_secondary"]
                     ).pack(anchor="w", padx=14, pady=(10, 4))

        self._preview_text = ctk.CTkTextbox(
            preview_card, font=("Courier New", 10),
            fg_color=t["bg_primary"],
            text_color=t["accent"],
            corner_radius=8, height=300
        )
        self._preview_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def _generate(self):
        inputs = {
            "name":       self._fields["name"].get().strip(),
            "birth_date": self._fields["birth_date"].get().strip(),
            "pet_name":   self._fields["pet_name"].get().strip(),
            "fav_number": self._fields["fav_number"].get().strip(),
            "keywords":   [k.strip() for k in
                           self._keywords_entry.get().split(",") if k.strip()],
        }

        gen = WordlistGenerator(inputs)
        self._words = gen.generate()
        count = len(self._words)
        self._stats_label.configure(text=f"Words generated: {count:,}")

        # Preview
        self._preview_text.configure(state="normal")
        self._preview_text.delete("1.0", "end")
        preview = self._words[:100]
        self._preview_text.insert("end", "\n".join(preview))
        self._preview_text.configure(state="disabled")

        # Save to DB
        db = DatabaseManager()
        db.save_wordlist_session({
            "session_name": self._session_entry.get().strip() or "Unnamed",
            "input_data": inputs,
            "total_generated": count,
        })

    def _export(self, fmt: str):
        if not self._words:
            return
        export_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "exports", "wordlists"
        )
        os.makedirs(export_dir, exist_ok=True)
        session = self._session_entry.get().strip() or "wordlist"
        from datetime import datetime
        ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(export_dir, f"{session}_{ts}.{fmt}")

        gen = WordlistGenerator({})
        if fmt == "txt":
            ok = gen.export_txt(path, self._words)
        else:
            ok = gen.export_csv(path, self._words)

        if ok:
            self._stats_label.configure(
                text=f"✅ Exported {len(self._words):,} words → {os.path.basename(path)}")

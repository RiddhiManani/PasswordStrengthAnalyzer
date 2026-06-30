"""
Sidebar navigation component.
"""
import customtkinter as ctk
from ui.theme import get_theme, FONTS, SIZES, NAV_ITEMS


class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, on_navigate, **kwargs):
        t = get_theme()
        super().__init__(
            parent,
            width=SIZES["sidebar_width"],
            corner_radius=0,
            fg_color=t["bg_sidebar"],
            **kwargs
        )
        self.on_navigate = on_navigate
        self._active = "dashboard"
        self._buttons = {}
        self._build()

    def _build(self):
        t = get_theme()

        # Logo block
        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.pack(fill="x", padx=12, pady=(18, 8))

        ctk.CTkLabel(
            logo_frame,
            text="🔒",
            font=("Consolas", 28),
            text_color=t["accent"]
        ).pack(side="left", padx=(4, 6))

        title_block = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_block.pack(side="left")
        ctk.CTkLabel(
            title_block,
            text="PassGuard",
            font=("Consolas", 14, "bold"),
            text_color=t["text_primary"]
        ).pack(anchor="w")
        ctk.CTkLabel(
            title_block,
            text="Security Suite",
            font=("Consolas", 9),
            text_color=t["text_secondary"]
        ).pack(anchor="w")

        # Divider
        ctk.CTkFrame(self, height=1, fg_color=t["border"]).pack(fill="x", padx=10, pady=8)

        # Section label
        ctk.CTkLabel(
            self,
            text="  NAVIGATION",
            font=("Consolas", 8),
            text_color=t["text_dim"],
            anchor="w"
        ).pack(fill="x", padx=14, pady=(4, 2))

        # Nav buttons
        for item in NAV_ITEMS:
            btn = ctk.CTkButton(
                self,
                text=f"  {item['icon']}  {item['label']}",
                font=("Consolas", 11),
                anchor="w",
                height=38,
                corner_radius=8,
                fg_color="transparent",
                hover_color=t["nav_hover_bg"],
                text_color=t["nav_idle_fg"],
                command=lambda i=item["id"]: self._on_click(i)
            )
            btn.pack(fill="x", padx=8, pady=2)
            self._buttons[item["id"]] = btn

        # Bottom spacer + version
        ctk.CTkLabel(
            self,
            text="v1.0.0  |  PassGuard",
            font=("Consolas", 8),
            text_color=t["text_dim"]
        ).pack(side="bottom", pady=12)

        ctk.CTkFrame(self, height=1, fg_color=t["border"]).pack(
            side="bottom", fill="x", padx=10, pady=2
        )

        self._set_active("dashboard")

    def _on_click(self, item_id: str):
        self._set_active(item_id)
        self.on_navigate(item_id)

    def _set_active(self, item_id: str):
        t = get_theme()
        for bid, btn in self._buttons.items():
            if bid == item_id:
                btn.configure(
                    fg_color=t["nav_active_bg"],
                    text_color=t["nav_active_fg"],
                    font=("Consolas", 11, "bold")
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=t["nav_idle_fg"],
                    font=("Consolas", 11)
                )
        self._active = item_id

    def set_active(self, item_id: str):
        self._set_active(item_id)

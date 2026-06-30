"""
Wrapper that embeds a Matplotlib figure inside a CTkFrame.
"""
import customtkinter as ctk
from ui.theme import get_theme


class ChartFrame(ctk.CTkFrame):
    def __init__(self, parent, title: str = "", **kwargs):
        t = get_theme()
        super().__init__(
            parent,
            corner_radius=12,
            fg_color=t["bg_card"],
            border_width=1,
            border_color=t["border"],
            **kwargs
        )
        self._canvas_widget = None
        self._canvas_obj    = None

        if title:
            ctk.CTkLabel(
                self, text=title,
                font=("Consolas", 10, "bold"),
                text_color=t["text_secondary"],
                anchor="w"
            ).pack(anchor="w", padx=12, pady=(8, 0))

        self._frame = ctk.CTkFrame(self, fg_color="transparent")
        self._frame.pack(fill="both", expand=True, padx=6, pady=6)

    def set_figure(self, fig):
        """Embed or replace a matplotlib figure."""
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        # Destroy previous canvas
        if self._canvas_widget:
            self._canvas_widget.destroy()
            self._canvas_widget = None

        canvas = FigureCanvasTkAgg(fig, master=self._frame)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.pack(fill="both", expand=True)
        self._canvas_widget = widget
        self._canvas_obj    = canvas

    def clear(self):
        if self._canvas_widget:
            self._canvas_widget.destroy()
            self._canvas_widget = None

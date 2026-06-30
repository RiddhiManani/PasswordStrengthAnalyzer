"""
Circular security gauge drawn on a Canvas widget.
"""
import tkinter as tk
import math
from ui.theme import get_theme, score_to_color


class CircularGauge(tk.Canvas):
    """
    Animated arc-based circular gauge showing a 0–100 security score.
    """

    def __init__(self, parent, size: int = 160, **kwargs):
        t = get_theme()
        kwargs.setdefault("bg", t["bg_card"])
        super().__init__(
            parent,
            width=size, height=size,
            highlightthickness=0,
            **kwargs
        )
        self._size = size
        self._score = 0
        self._target = 0
        self._animating = False
        self._draw(0)

    def set_score(self, score: int, animate: bool = True):
        self._target = max(0, min(100, score))
        if animate:
            self._animate()
        else:
            self._score = self._target
            self._draw(self._score)

    def _animate(self):
        if self._score < self._target:
            self._score = min(self._score + 2, self._target)
        elif self._score > self._target:
            self._score = max(self._score - 2, self._target)
        self._draw(self._score)
        if self._score != self._target:
            self.after(16, self._animate)

    def _draw(self, score: int):
        self.delete("all")
        t = get_theme()
        s = self._size
        pad = 14
        x0, y0 = pad, pad
        x1, y1 = s - pad, s - pad
        cx, cy = s // 2, s // 2

        # Background ring
        self.create_arc(x0, y0, x1, y1,
                        start=135, extent=270,
                        style="arc",
                        outline=t["border"],
                        width=12)

        # Score arc
        color = score_to_color(score)
        extent = (score / 100) * 270
        if extent > 0:
            self.create_arc(x0, y0, x1, y1,
                            start=135, extent=extent,
                            style="arc",
                            outline=color,
                            width=12)

        # Glow dot at end of arc
        if extent > 0:
            angle_deg = 135 + extent
            angle_rad = math.radians(angle_deg)
            r = (s - 2 * pad) / 2
            dot_x = cx + r * math.cos(math.radians(angle_deg))
            dot_y = cy - r * math.sin(math.radians(angle_deg))
            self.create_oval(dot_x - 6, dot_y - 6, dot_x + 6, dot_y + 6,
                             fill=color, outline="")

        # Center text
        self.create_text(cx, cy - 8,
                         text=str(score),
                         font=("Consolas", 26, "bold"),
                         fill=color)
        self.create_text(cx, cy + 16,
                         text="/ 100",
                         font=("Consolas", 9),
                         fill=t["text_secondary"])
        self.create_text(cx, cy + 30,
                         text="SCORE",
                         font=("Consolas", 7),
                         fill=t["text_dim"])


class StrengthBar(tk.Canvas):
    """
    Horizontal animated strength progress bar.
    """

    def __init__(self, parent, width: int = 300, height: int = 18, **kwargs):
        t = get_theme()
        kwargs.setdefault("bg", t["bg_card"])
        super().__init__(
            parent,
            width=width, height=height,
            highlightthickness=0,
            **kwargs
        )
        self._w = width
        self._h = height
        self._score = 0
        self._target = 0
        self._draw(0)

    def set_score(self, score: int, animate: bool = True):
        self._target = max(0, min(100, score))
        if animate:
            self._animate()
        else:
            self._score = self._target
            self._draw(self._score)

    def _animate(self):
        step = max(1, abs(self._target - self._score) // 5)
        if self._score < self._target:
            self._score = min(self._score + step, self._target)
        elif self._score > self._target:
            self._score = max(self._score - step, self._target)
        self._draw(self._score)
        if self._score != self._target:
            self.after(20, self._animate)

    def _draw(self, score: int):
        self.delete("all")
        t = get_theme()
        r = self._h // 2

        # Background
        self.create_rounded_rect(0, 0, self._w, self._h, r, fill=t["bg_primary"], outline="")

        # Fill
        fill_w = int((score / 100) * self._w)
        if fill_w > 0:
            color = score_to_color(score)
            self.create_rounded_rect(0, 0, fill_w, self._h, r, fill=color, outline="")

    def create_rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        pts = [
            x1 + r, y1, x2 - r, y1,
            x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2,
            x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r,
            x1, y1 + r, x1, y1,
        ]
        return self.create_polygon(pts, smooth=True, **kwargs)


class EntropyRing(tk.Canvas):
    """
    Arc ring showing entropy level relative to 128-bit maximum.
    """

    def __init__(self, parent, size: int = 120, **kwargs):
        t = get_theme()
        kwargs.setdefault("bg", t["bg_card"])
        super().__init__(
            parent,
            width=size, height=size,
            highlightthickness=0,
            **kwargs
        )
        self._size = size
        self._entropy = 0.0
        self._target  = 0.0
        self._draw(0.0)

    def set_entropy(self, bits: float, animate: bool = True):
        self._target = max(0.0, min(128.0, bits))
        if animate:
            self._animate()
        else:
            self._entropy = self._target
            self._draw(self._entropy)

    def _animate(self):
        step = max(0.5, abs(self._target - self._entropy) / 10)
        if self._entropy < self._target:
            self._entropy = min(self._entropy + step, self._target)
        elif self._entropy > self._target:
            self._entropy = max(self._entropy - step, self._target)
        self._draw(self._entropy)
        if abs(self._entropy - self._target) > 0.1:
            self.after(16, self._animate)

    def _draw(self, bits: float):
        self.delete("all")
        t = get_theme()
        s = self._size
        pad = 12
        cx, cy = s // 2, s // 2

        # Background ring
        self.create_arc(pad, pad, s - pad, s - pad,
                        start=90, extent=360,
                        style="arc", outline=t["border"], width=10)

        # Entropy arc (purple/accent2)
        pct = bits / 128.0
        extent = pct * 360
        if extent > 0:
            color = "#7c3aed" if bits < 50 else ("#ffd700" if bits < 70 else "#00ff88")
            self.create_arc(pad, pad, s - pad, s - pad,
                            start=90, extent=-extent,
                            style="arc", outline=color, width=10)

        self.create_text(cx, cy - 6,
                         text=f"{bits:.0f}",
                         font=("Consolas", 18, "bold"),
                         fill=t["text_primary"])
        self.create_text(cx, cy + 10,
                         text="bits",
                         font=("Consolas", 8),
                         fill=t["text_secondary"])

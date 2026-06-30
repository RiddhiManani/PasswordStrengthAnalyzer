"""
Root application window — manages sidebar navigation and view switching.
"""
import customtkinter as ctk
from ui.theme import get_theme, is_dark
from ui.components.sidebar import Sidebar
from ui.views.dashboard_view  import DashboardView
from ui.views.analyzer_view   import AnalyzerView
from ui.views.generator_view  import GeneratorView
from ui.views.wordlist_view   import WordlistView
from ui.views.analytics_view  import AnalyticsView
from ui.views.reports_view    import ReportsView
from ui.views.settings_view   import SettingsView


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self._views: dict = {}
        self._active_view = None
        self._setup_window()
        self._build_layout()
        self._navigate("dashboard")

    def _setup_window(self):
        t = get_theme()
        self.title("PassGuard — Security Intelligence Dashboard")
        self.geometry("1280x800")
        self.minsize(1000, 680)
        self.configure(fg_color=t["bg_primary"])

        # Apply CustomTkinter appearance
        ctk.set_appearance_mode("dark" if is_dark() else "light")
        ctk.set_default_color_theme("dark-blue")

        # Window icon workaround (no external icon file needed)
        try:
            self.iconbitmap(default="")
        except Exception:
            pass

    def _build_layout(self):
        t = get_theme()

        # ── Header bar ─────────────────────────────────────────────────────────
        self._header = ctk.CTkFrame(
            self, height=52, corner_radius=0,
            fg_color=t["bg_header"],
            border_width=0
        )
        self._header.pack(fill="x", side="top")
        self._header.pack_propagate(False)
        self._build_header()

        # ── Body (sidebar + content) ───────────────────────────────────────────
        body = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        body.pack(fill="both", expand=True)

        # Sidebar
        self._sidebar = Sidebar(body, on_navigate=self._navigate)
        self._sidebar.pack(side="left", fill="y")

        # Vertical separator
        ctk.CTkFrame(body, width=1, corner_radius=0,
                     fg_color=t["border"]).pack(side="left", fill="y")

        # Content area
        self._content = ctk.CTkFrame(body, fg_color=t["bg_primary"],
                                      corner_radius=0)
        self._content.pack(side="left", fill="both", expand=True)

    def _build_header(self):
        t = get_theme()
        # Left: logo text
        ctk.CTkLabel(
            self._header,
            text="  🔒  PassGuard  ·  Security Intelligence Dashboard",
            font=("Consolas", 13, "bold"),
            text_color=t["accent"]
        ).pack(side="left", padx=8)

        # Right: status + theme toggle
        right = ctk.CTkFrame(self._header, fg_color="transparent")
        right.pack(side="right", padx=12)

        # Live status dot
        self._status_dot = ctk.CTkLabel(
            right, text="● LIVE",
            font=("Consolas", 9, "bold"),
            text_color=t["safe"]
        )
        self._status_dot.pack(side="left", padx=(0, 16))

        # Theme toggle button
        self._theme_btn = ctk.CTkButton(
            right,
            text="☀ Light" if is_dark() else "☾ Dark",
            width=90, height=30,
            corner_radius=8,
            font=("Consolas", 9),
            fg_color=t["bg_card"],
            hover_color=t["border"],
            text_color=t["text_secondary"],
            border_width=1, border_color=t["border"],
            command=self._toggle_theme
        )
        self._theme_btn.pack(side="left")

    def _navigate(self, view_id: str):
        # Hide active view
        if self._active_view and self._active_view.winfo_exists():
            self._active_view.pack_forget()

        # Build view on first visit (lazy init)
        if view_id not in self._views:
            self._views[view_id] = self._create_view(view_id)

        view = self._views[view_id]
        view.pack(fill="both", expand=True)
        self._active_view = view
        self._sidebar.set_active(view_id)

        # Refresh data-driven views
        if hasattr(view, "refresh"):
            try:
                view.refresh()
            except Exception:
                pass

    def _create_view(self, view_id: str):
        p = self._content   # parent widget
        match view_id:
            case "dashboard":  return DashboardView(p)
            case "analyzer":   return AnalyzerView(p)
            case "generator":  return GeneratorView(p)
            case "wordlist":   return WordlistView(p)
            case "analytics":  return AnalyticsView(p)
            case "reports":    return ReportsView(p)
            case "settings":   return SettingsView(p, on_theme_change=self._apply_theme)
            case _:            return DashboardView(p)

    def _toggle_theme(self):
        from ui.theme import toggle_theme
        new = toggle_theme()
        self._apply_theme(new)

    def _apply_theme(self, theme_name: str):
        ctk.set_appearance_mode("dark" if theme_name == "dark" else "light")
        label = "☀ Light" if theme_name == "dark" else "☾ Dark"
        self._theme_btn.configure(text=label)
        # Rebuild views on next visit
        self._views.clear()
        self._navigate("dashboard")

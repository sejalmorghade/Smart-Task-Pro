import customtkinter as ctk
from ui.styles import Styles

class Sidebar(ctk.CTkFrame):
    """
    Left-hand sidebar navigation panel containing application branding 
    and switching controllers.
    """
    def __init__(self, parent, on_navigate_callback):
        super().__init__(
            parent,
            fg_color=Styles.COLOR_BG_SIDEBAR,
            corner_radius=0,
            border_width=0
        )
        self.parent = parent
        self.on_navigate = on_navigate_callback
        self.nav_buttons = {}
        self.current_page = None

        # Load configuration settings
        self.accent_name = parent.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])
        self.font_size = parent.settings_manager.get("font_size")

        # UI Setup
        self._create_header()
        self._create_nav_links()
        
        # Select dashboard by default
        self.select_page("dashboard")

    def _create_header(self):
        # App logo container
        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.pack(fill="x", padx=24, pady=(36, 40))

        # Brand Icon
        logo_icon = ctk.CTkLabel(
            logo_frame,
            text=Styles.ICONS["logo"],
            font=Styles.get_font(self.font_size, "title"),
            text_color=self.accent["main"]
        )
        logo_icon.pack(side="left", padx=(0, 10))

        # Brand Text
        logo_text = ctk.CTkLabel(
            logo_frame,
            text="SmartTask Pro",
            font=Styles.get_font(self.font_size, "header", bold=True),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        logo_text.pack(side="left")

    def _create_nav_links(self):
        # Nav buttons spec: (Page Name, Icon Key, Display Label)
        nav_items = [
            ("dashboard", "dashboard", "Dashboard"),
            ("all_tasks", "tasks", "All Tasks"),
            ("completed", "completed", "Completed"),
            ("pending", "pending", "Pending"),
            ("settings", "settings", "Settings"),
            ("about", "about", "About")
        ]

        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.pack(fill="both", expand=True, padx=16, pady=0)

        for page_name, icon_key, label in nav_items:
            # Combine icon unicode with text
            btn_text = f"  {Styles.ICONS[icon_key]}    {label}"
            
            # Rounded button layout
            btn = ctk.CTkButton(
                button_frame,
                text=btn_text,
                anchor="w",
                font=Styles.get_font(self.font_size, "body", bold=True),
                height=46,
                corner_radius=Styles.CORNER_RADIUS_BUTTON,
                fg_color="transparent",
                text_color=Styles.COLOR_TEXT_SECONDARY,
                hover_color=("#E5E5EA", "#2C2C2E"),
                command=lambda p=page_name: self._handle_click(p)
            )
            # Add bottom margins between navigation links
            btn.pack(fill="x", pady=6)
            self.nav_buttons[page_name] = btn

    def _handle_click(self, page_name):
        self.select_page(page_name)
        self.on_navigate(page_name)

    def select_page(self, page_name):
        """Highlights the selected page button and resets others."""
        if self.current_page:
            # Revert old active button styles
            old_btn = self.nav_buttons.get(self.current_page)
            if old_btn:
                old_btn.configure(
                    fg_color="transparent",
                    text_color=Styles.COLOR_TEXT_SECONDARY,
                    hover_color=("#E5E5EA", "#2C2C2E")
                )

        # Apply active theme styles to new selected button
        new_btn = self.nav_buttons.get(page_name)
        if new_btn:
            new_btn.configure(
                fg_color=self.accent["main"],
                text_color="#FFFFFF",
                hover_color=self.accent["hover"]
            )
        self.current_page = page_name

    def refresh_styles(self):
        """Refreshes font sizes and accent theme colors from changed settings."""
        self.accent_name = self.parent.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])
        self.font_size = self.parent.settings_manager.get("font_size")
        
        # Redraw all elements with new fonts and colors
        # Clear/refresh buttons
        for page_name, btn in self.nav_buttons.items():
            btn.configure(font=Styles.get_font(self.font_size, "body", bold=True))
            if page_name == self.current_page:
                btn.configure(
                    fg_color=self.accent["main"],
                    hover_color=self.accent["hover"]
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    hover_color=("#E5E5EA", "#2C2C2E"),
                    text_color=Styles.COLOR_TEXT_SECONDARY
                )

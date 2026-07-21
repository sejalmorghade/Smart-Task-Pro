import customtkinter as ctk
from ui.styles import Styles

class AboutPage(ctk.CTkFrame):
    """
    An elegant information panel detailing developer context,
    application version, and the underlying python stack.
    """
    def __init__(self, parent, controller):
        super().__init__(
            parent,
            fg_color="transparent"
        )
        self.parent = parent
        self.controller = controller

        self.font_size = controller.settings_manager.get("font_size")
        self.accent_name = controller.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])

        self._build_ui()

    def _build_ui(self):
        # Page Title
        self.lbl_title = ctk.CTkLabel(
            self,
            text="About",
            font=Styles.get_font(self.font_size, "title", bold=True),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        self.lbl_title.pack(anchor="w", pady=(0, 20))

        # Main Info Card
        info_card = ctk.CTkFrame(
            self,
            fg_color=Styles.COLOR_BG_CARD,
            corner_radius=Styles.CORNER_RADIUS_CARD,
            border_color=Styles.COLOR_BORDER,
            border_width=1
        )
        info_card.pack(fill="both", expand=True, padx=2, pady=2)

        # Content container
        content = ctk.CTkFrame(info_card, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=32, pady=32)

        # Header Logo Icon
        self.lbl_logo = ctk.CTkLabel(
            content,
            text=Styles.ICONS["logo"],
            font=("Inter", 48),
            text_color=self.accent["main"]
        )
        self.lbl_logo.pack(pady=(10, 8))

        # Application Title
        self.lbl_app_name = ctk.CTkLabel(
            content,
            text="SmartTask Pro",
            font=Styles.get_font(self.font_size, "title", bold=True),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        self.lbl_app_name.pack()

        # Application Version
        self.lbl_app_version = ctk.CTkLabel(
            content,
            text="Version 1.0.0 (Production Build)",
            font=Styles.get_font(self.font_size, "caption", bold=True),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        self.lbl_app_version.pack(pady=(0, 24))

        # Description text
        self.lbl_desc = ctk.CTkLabel(
            content,
            text="SmartTask Pro is a high-performance, modern task management desktop client designed to streamline personal workflows, structure daily tasks, and boost organizational productivity. Built using a sleek layout with CustomTkinter, it features real-time clock monitoring, task prioritization, automatic JSON file backups, and responsive data analytics.",
            font=Styles.get_font(self.font_size, "body"),
            text_color=Styles.COLOR_TEXT_PRIMARY,
            wraplength=480,
            justify="center"
        )
        self.lbl_desc.pack(pady=(0, 28))

        # Tech Stack Section
        self.lbl_tech_title = ctk.CTkLabel(
            content,
            text="TECHNOLOGY STACK USED",
            font=Styles.get_font(self.font_size, "caption", bold=True),
            text_color=self.accent["main"]
        )
        self.lbl_tech_title.pack(pady=(0, 12))

        # Horizontal Row for Tech Badges
        tech_row = ctk.CTkFrame(content, fg_color="transparent")
        tech_row.pack()

        technologies = ["Python 3.12", "CustomTkinter", "tkcalendar", "Pillow", "JSON"]
        self._tech_labels = []
        for tech in technologies:
            badge = ctk.CTkFrame(
                tech_row,
                fg_color=("#F2F2F7", "#2C2C2E"),
                corner_radius=8,
                height=26
            )
            badge.pack(side="left", padx=6)
            badge.pack_propagate(False)

            lbl = ctk.CTkLabel(
                badge,
                text=tech,
                font=Styles.get_font(self.font_size, "caption", bold=True),
                text_color=Styles.COLOR_TEXT_PRIMARY
            )
            lbl.pack(padx=8, fill="both", expand=True)
            self._tech_labels.append(lbl)

        # Footer / Developer info
        self.lbl_footer = ctk.CTkLabel(
            content,
            text="Designed & Developed with Passion • © 2026 All Rights Reserved",
            font=Styles.get_font(self.font_size, "caption"),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        self.lbl_footer.pack(side="bottom", pady=(24, 0))

    def refresh_styles(self):
        """Dynamic color update."""
        self.font_size = self.controller.settings_manager.get("font_size")
        self.accent_name = self.controller.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])

        self.lbl_title.configure(font=Styles.get_font(self.font_size, "title", bold=True))
        self.lbl_logo.configure(text_color=self.accent["main"])
        self.lbl_app_name.configure(font=Styles.get_font(self.font_size, "title", bold=True))
        self.lbl_app_version.configure(font=Styles.get_font(self.font_size, "caption", bold=True))
        self.lbl_desc.configure(font=Styles.get_font(self.font_size, "body"))
        self.lbl_tech_title.configure(
            text_color=self.accent["main"],
            font=Styles.get_font(self.font_size, "caption", bold=True)
        )
        self.lbl_footer.configure(font=Styles.get_font(self.font_size, "caption"))
        
        for lbl in self._tech_labels:
            lbl.configure(font=Styles.get_font(self.font_size, "caption", bold=True))

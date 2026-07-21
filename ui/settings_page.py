import customtkinter as ctk
from ui.styles import Styles

class SettingsPage(ctk.CTkFrame):
    """
    Settings configuration interface. Allows updating theme modes,
    color accents, default task settings, and font scaling dynamically.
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
            text="Settings",
            font=Styles.get_font(self.font_size, "title", bold=True),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        self.lbl_title.pack(anchor="w", pady=(0, 20))

        # Main Settings Container Card
        settings_card = ctk.CTkFrame(
            self,
            fg_color=Styles.COLOR_BG_CARD,
            corner_radius=Styles.CORNER_RADIUS_CARD,
            border_color=Styles.COLOR_BORDER,
            border_width=1
        )
        settings_card.pack(fill="both", expand=True, padx=2, pady=2)

        # Scrollable container for settings rows
        scroll_frame = ctk.CTkScrollableFrame(
            settings_card,
            fg_color="transparent",
            scrollbar_button_color=Styles.COLOR_BORDER,
            scrollbar_button_hover_color=Styles.COLOR_BORDER_HOVER
        )
        scroll_frame.pack(fill="both", expand=True, padx=12, pady=16)

        # 1. Theme Configuration
        self._add_setting_row(
            scroll_frame,
            "Appearance Mode",
            "Toggle between light and dark backgrounds.",
            self._create_theme_selector,
            Styles.ICONS["appearance"]
        )

        # 2. Accent Color Choice
        self._add_setting_row(
            scroll_frame,
            "Accent Color",
            "Select the highlight color for active UI elements.",
            self._create_accent_selector,
            Styles.ICONS["accent"]
        )

        # 3. Font Scale Size
        self._add_setting_row(
            scroll_frame,
            "Text Size",
            "Increase or decrease reading typography scale.",
            self._create_font_selector,
            Styles.ICONS["text_size"]
        )

        # 4. Default Category
        self._add_setting_row(
            scroll_frame,
            "Default Category",
            "Set category automatically assigned to new tasks.",
            self._create_category_selector,
            Styles.ICONS["category"]
        )

        # 5. Default Priority
        self._add_setting_row(
            scroll_frame,
            "Default Priority",
            "Set default priority tag for task initialization.",
            self._create_priority_selector,
            Styles.ICONS["priority"]
        )

    def _add_setting_row(self, parent, title, desc, create_widget, icon):
        """Creates a modern settings row with icon, text and control."""

        # Outer row card
        row = ctk.CTkFrame(
            parent,
            fg_color=Styles.COLOR_BG_MAIN,
            corner_radius=10,
            border_width=1,
            border_color=Styles.COLOR_BORDER
        )
        row.pack(
            fill="x",
            pady=(0, 10),
            padx=8
        )

        # Inner content wrapper
        content = ctk.CTkFrame(
            row,
            fg_color="transparent"
        )
        content.pack(
            fill="x",
            padx=16,
            pady=14
        )

        # Icon
        lbl_icon = ctk.CTkLabel(
            content,
            text=icon,
            font=ctk.CTkFont(
        size=28
    ),
            text_color=self.accent["main"],
            width=42
        )
        lbl_icon.pack(
            side="left",
            padx=(0, 12)
        )

        # Left text column
        text_col = ctk.CTkFrame(
            content,
            fg_color="transparent"
        )
        text_col.pack(
            side="left",
            fill="x",
            expand=True
        )

        lbl_tit = ctk.CTkLabel(
            text_col,
            text=title,
            font=Styles.get_font(
                self.font_size,
                "body",
                bold=True
            ),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        lbl_tit.pack(
            anchor="w"
        )

        lbl_desc = ctk.CTkLabel(
            text_col,
            text=desc,
            font=Styles.get_font(
                self.font_size,
                "caption"
            ),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        lbl_desc.pack(
            anchor="w",
            pady=(3, 0)
        )

        # Right-side control
        control = create_widget(content)
        control.pack(
            side="right",
            padx=(20, 0)
        )

        # Keep references for dynamic font updates
        if not hasattr(self, "_rows_texts"):
            self._rows_texts = []

        self._rows_texts.append(
            (lbl_tit, lbl_desc)
        )

    def _create_theme_selector(self, parent):
        current_theme = self.controller.settings_manager.get("theme")
        
        selector = ctk.CTkSegmentedButton(
            parent,
            values=["Light", "Dark", "System"],
            font=Styles.get_font(self.font_size, "body"),
            height=32,
            selected_color=self.accent["main"],
            selected_hover_color=self.accent["hover"],
            command=self._on_theme_changed
        )
        selector.set(current_theme)
        self.theme_selector = selector
        return selector

    def _create_accent_selector(self, parent):
        current_accent = self.controller.settings_manager.get("accent_color")
        
        selector = ctk.CTkComboBox(
            parent,
            values=["Blue", "Purple", "Green", "Orange"],
            font=Styles.get_font(self.font_size, "body"),
            height=32,
            width=130,
            corner_radius=6,
            border_color=Styles.COLOR_BORDER,
            fg_color=Styles.COLOR_BG_MAIN,
            state="readonly",
            command=self._on_accent_changed
        )
        selector.set(current_accent)
        self.accent_selector = selector
        return selector

    def _create_font_selector(self, parent):
        current_font = self.controller.settings_manager.get("font_size")
        
        selector = ctk.CTkSegmentedButton(
            parent,
            values=["Small", "Medium", "Large"],
            font=Styles.get_font(self.font_size, "body"),
            height=32,
            selected_color=self.accent["main"],
            selected_hover_color=self.accent["hover"],
            command=self._on_font_changed
        )
        selector.set(current_font)
        self.font_selector = selector
        return selector

    def _create_category_selector(self, parent):
        current_cat = self.controller.settings_manager.get("default_category")
        
        selector = ctk.CTkComboBox(
            parent,
            values=["Personal", "Work", "Study", "Other"],
            font=Styles.get_font(self.font_size, "body"),
            height=32,
            width=130,
            corner_radius=6,
            border_color=Styles.COLOR_BORDER,
            fg_color=Styles.COLOR_BG_MAIN,
            state="readonly",
            command=lambda v: self.controller.update_setting("default_category", v)
        )
        selector.set(current_cat)
        return selector

    def _create_priority_selector(self, parent):
        current_pri = self.controller.settings_manager.get("default_priority")
        
        selector = ctk.CTkComboBox(
            parent,
            values=["High", "Medium", "Low"],
            font=Styles.get_font(self.font_size, "body"),
            height=32,
            width=130,
            corner_radius=6,
            border_color=Styles.COLOR_BORDER,
            fg_color=Styles.COLOR_BG_MAIN,
            state="readonly",
            command=lambda v: self.controller.update_setting("default_priority", v)
        )
        selector.set(current_pri)
        return selector

    def _on_theme_changed(self, val):
        self.controller.update_setting("theme", val)
        # Apply theme instantly in CustomTkinter engine
        mode_map = {"Light": "light", "Dark": "dark", "System": "system"}
        ctk.set_appearance_mode(mode_map.get(val, "light"))

    def _on_accent_changed(self, val):
        self.controller.update_setting("accent_color", val)
        self.controller.refresh_ui_styles()

    def _on_font_changed(self, val):
        self.controller.update_setting("font_size", val)
        self.controller.refresh_ui_styles()

    def refresh_styles(self):
        """Update colors and fonts after settings modifications."""
        self.font_size = self.controller.settings_manager.get("font_size")
        self.accent_name = self.controller.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])

        # Update page title
        self.lbl_title.configure(font=Styles.get_font(self.font_size, "title", bold=True))

        # Update row texts fonts
        for lbl_tit, lbl_desc in self._rows_texts:
            lbl_tit.configure(font=Styles.get_font(self.font_size, "body", bold=True))
            lbl_desc.configure(font=Styles.get_font(self.font_size, "caption"))

        # Update segmented buttons colors
        for sb in [self.theme_selector, self.font_selector]:
            sb.configure(
                font=Styles.get_font(self.font_size, "body"),
                selected_color=self.accent["main"],
                selected_hover_color=self.accent["hover"]
            )
            
        self.accent_selector.configure(font=Styles.get_font(self.font_size, "body"))

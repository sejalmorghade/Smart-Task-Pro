class Styles:
    """
    Central design system containing visual tokens, colors, fonts,
    and styles for the CustomTkinter UI.
    """
    # Color Accents
    ACCENTS = {
        "Blue": {"main": "#007AFF", "hover": "#0051D5", "light_bg": "#E3F2FD"},
        "Purple": {"main": "#AF52DE", "hover": "#7D3CA8", "light_bg": "#F3E5F5"},
        "Green": {"main": "#34C759", "hover": "#248A3D", "light_bg": "#E8F5E9"},
        "Orange": {"main": "#FF9500", "hover": "#C77400", "light_bg": "#FFF3E0"}
    }

    # Corner Radii
    CORNER_RADIUS_CARD = 16
    CORNER_RADIUS_BUTTON = 10
    CORNER_RADIUS_ENTRY = 8

    # Backgrounds & Cards (Light, Dark)
    COLOR_BG_MAIN = ("#FAFAFC", "#121212")
    COLOR_BG_SIDEBAR = ("#F2F2F7", "#1A1A1C")
    COLOR_BG_CARD = ("#FFFFFF", "#1E1E1E")
    
    # Text colors
    COLOR_TEXT_PRIMARY = ("#1C1C1E", "#F5F5F7")
    COLOR_TEXT_SECONDARY = ("#8E8E93", "#8E8E93")
    
    # Borders
    COLOR_BORDER = ("#E5E5EA", "#2C2C2E")
    COLOR_BORDER_HOVER = ("#D1D1D6", "#3A3A3C")

    # Priority Colors
    PRIORITY_COLORS = {
        "High": {"bg": ("#FFEBEB", "#3D1A1A"), "text": ("#FF3B30", "#FF453A"), "border": ("#FFA4A4", "#5E2525")},
        "Medium": {"bg": ("#FFF3E0", "#3D2B1A"), "text": ("#FF9500", "#FF9F0A"), "border": ("#FFD180", "#5E3D25")},
        "Low": {"bg": ("#E8F5E9", "#1A3D1E"), "text": ("#34C759", "#30D158"), "border": ("#A5D6A7", "#255E2B")}
    }

    # Category Color Indicators
    CATEGORY_COLORS = {
        "Personal": {"bg": ("#E3F2FD", "#1A2E3D"), "text": ("#007AFF", "#0A84FF")},
        "Work": {"bg": ("#F3E5F5", "#351A3D"), "text": ("#AF52DE", "#BF5AF2")},
        "Study": {"bg": ("#E0F2F1", "#1A3D39"), "text": ("#009688", "#64FFDA")},
        "Other": {"bg": ("#F5F5F5", "#2C2C2E"), "text": ("#757575", "#AEAEB2")}
    }

    # Font Sizes mapping
    FONT_SIZES = {
        "Small": {
            "title": 18,
            "header": 14,
            "body": 12,
            "caption": 10
        },
        "Medium": {
            "title": 20,
            "header": 16,
            "body": 13,
            "caption": 11
        },
        "Large": {
            "title": 24,
            "header": 18,
            "body": 15,
            "caption": 13
        }
    }

    # Unicode Icons for modern look without external file assets dependency
    ICONS = {
        "dashboard": "📊",
        "tasks": "📋",
        "completed": "✅",
        "pending": "⏳",
        "settings": "⚙️",
        "about": "ℹ️",
        "search": "🔍",
        "add": "➕",
        "edit": "✏️",
        "delete": "🗑️",
        "clock": "🕒",
        "calendar": "📅",
        "check": "✔",
        "uncheck": "➖",
        "chevron_right": "›",
        "category": "📁",
        "priority": "⚡",
        "logo": "✨",
        "arrow_up": "▲",
        "arrow_down": "▼",
        "appearance": "🌗",
        "accent": "🎨",
        "text_size": "🔤",
    }

    @classmethod
    def get_font(cls, size_name, role="body", bold=False):
        """Returns the font tuple with the requested size and role."""
        sizes = cls.FONT_SIZES.get(size_name, cls.FONT_SIZES["Medium"])
        font_size = sizes.get(role, 13)
        weight = "bold" if bold else "normal"
        # Using standard premium sans-serif typography across platforms
        return ("Inter", font_size, weight)

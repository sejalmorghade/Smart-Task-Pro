import tkinter as tk
import customtkinter as ctk
from datetime import datetime
from ui.styles import Styles

class CircularProgress(ctk.CTkFrame):
    """
    A custom canvas-based circular progress indicator that displays 
    completion percentage.
    """
    def __init__(self, parent, controller, size=140, thickness=12, **kwargs):
        super().__init__(parent, fg_color=Styles.COLOR_BG_CARD, **kwargs)
        self.size = size
        self.thickness = thickness
        self.percentage = 0.0
        self.controller = controller

        # Colors from style theme
        self.bg_theme_color = "#FFFFFF"
        self.accent_name = self.controller.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])

        # Canvas Setup
        is_dark = ctk.get_appearance_mode() == "Dark"
        canvas_bg = "#1E1E1E" if is_dark else "#FFFFFF"

        self.canvas = tk.Canvas(
            self,
            width=self.size,
            height=self.size,
            bg=canvas_bg, # will be set in draw
            highlightthickness=0,
            bd=0
        )
        self.canvas.pack()
        
        # Initial draw
        self.draw()

    def set_progress(self, percentage):
        """Sets progress percentage (0.0 to 100.0) and updates display."""
        self.percentage = max(0.0, min(100.0, percentage))
        self.draw()

    def refresh_theme(self):
        """Updates themes and colors dynamically when settings change."""
        self.accent_name = self.controller.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])
        self.draw()

    def draw(self):
        """Draws/Redraws the circular progress wheel."""
        self.canvas.delete("all")
        
        # Query active canvas backgrounds depending on mode
        is_dark = ctk.get_appearance_mode() == "Dark"
        bg_color = "#1E1E1E" if is_dark else "#FFFFFF"
        self.canvas.configure(bg=bg_color)

        x0 = self.thickness
        y0 = self.thickness
        x1 = self.size - self.thickness
        y1 = self.size - self.thickness

        # Draw secondary placeholder ring
        ring_bg = "#2C2C2E" if is_dark else "#E5E5EA"
        self.canvas.create_oval(
            x0, y0, x1, y1,
            outline=ring_bg,
            width=self.thickness
        )

        # Calculate arc extend angle (360 degrees total, starts at top: 90 degrees)
        extent = -(self.percentage / 100.0) * 360
        
        # Draw accent progress arc
        if self.percentage >= 100:
            # 100% completion → full blue/accent ring
            self.canvas.create_oval(
                x0, y0, x1, y1,
                outline=self.accent["main"],
                width=self.thickness
            )

        elif self.percentage > 0:
            # Partial progress → blue arc over grey ring
            self.canvas.create_arc(
                x0, y0, x1, y1,
                start=90,
                extent=extent,
                outline=self.accent["main"],
                width=self.thickness,
                style="arc"
            )

        # Text in the center
        text_color = "#F5F5F7" if is_dark else "#1C1C1E"
        self.canvas.create_text(
            self.size // 2,
            self.size // 2,
            text=f"{int(self.percentage)}%",
            fill=text_color,
            font=("Inter", 22, "bold")
        )


class Dashboard(ctk.CTkFrame):
    """
    Dashboard view summarizing total tasks, completions, pending status, 
    activity logs, and displaying a live clock and date.
    """
    def __init__(self, parent, controller):
        super().__init__(
            parent,
            fg_color="transparent"
        )
        self.parent = parent  # Main application core
        self.controller = controller

        # Load values
        self.font_size = controller.settings_manager.get("font_size")
        self.accent_name = controller.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])

        # Grid configuration
        self.grid_columnconfigure(0, weight=2) # Stats and progress
        self.grid_columnconfigure(1, weight=1) # Clock and activity log
        self.grid_rowconfigure(0, weight=1)

        self._build_left_section()
        self._build_right_section()
        
        # Start clock ticking
        self.update_clock()

    def _build_left_section(self):
        # Container for stats
        left_container = ctk.CTkFrame(self, fg_color="transparent")
        left_container.grid(row=0, column=0, sticky="nsew", padx=(0, 16), pady=0)

        # Welcome text
        self.lbl_welcome = ctk.CTkLabel(
            left_container,
            text="Welcome Back!",
            font=Styles.get_font(self.font_size, "title", bold=True),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        self.lbl_welcome.pack(anchor="w", pady=(0, 1))

        self.lbl_subtitle = ctk.CTkLabel(
            left_container,
            text="Here's an overview of your task progress today.",
            font=Styles.get_font(self.font_size, "body"),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        self.lbl_subtitle.pack(anchor="w", pady=(0, 24))

        # Stats Cards Row
        stats_frame = ctk.CTkFrame(left_container, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 24))

        # Total Card
        self.card_total = self._create_stat_card(stats_frame, "Total Tasks", "0", self.accent["main"])
        self.card_total.pack(side="left", fill="x", expand=True, padx=(0, 10))

        # Completed Card
        self.card_completed = self._create_stat_card(stats_frame, "Completed", "0", "#34C759")
        self.card_completed.pack(side="left", fill="x", expand=True, padx=(10, 10))

        # Pending Card
        self.card_pending = self._create_stat_card(stats_frame, "Pending", "0", "#FF9500")
        self.card_pending.pack(side="left", fill="x", expand=True, padx=(10, 0))

        # Analytics / Progress Ring card
        progress_card = ctk.CTkFrame(
            left_container,
            fg_color=Styles.COLOR_BG_CARD,
            corner_radius=Styles.CORNER_RADIUS_CARD,
            border_color=Styles.COLOR_BORDER,
            border_width=1
        )
        progress_card.pack(fill="both", expand=True)

        lbl_progress_title = ctk.CTkLabel(
            progress_card,
            text="Task Completion Performance",
            font=Styles.get_font(self.font_size, "header", bold=True),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        lbl_progress_title.pack(anchor="w", padx=24, pady=(24, 12))

        # Ring wrapper (side by side with descriptor label)
        ring_row = ctk.CTkFrame(progress_card, fg_color="transparent")
        ring_row.pack(fill="both", expand=True, padx=20, pady=(12, 24))

        self.progress_ring = CircularProgress(ring_row, self.controller, size=260, thickness=31)
        self.progress_ring.pack(side="left", padx=(70, 20))

        desc_col = ctk.CTkFrame(ring_row, fg_color="transparent")
        desc_col.pack(anchor="center", fill="x", padx=(80,10), pady=(22,0))

        self.lbl_progress_percent = ctk.CTkLabel(
            desc_col,
            text="0% Complete",
            font=Styles.get_font(self.font_size, "title", bold=True),
            text_color=self.accent["main"],
            anchor="w"
        )
        self.lbl_progress_percent.pack(anchor="w", padx=(30, 4), pady=(16, 4))

        self.lbl_progress_desc = ctk.CTkLabel(
            desc_col,
            text="No tasks created yet. Add new assignments to build momentum!",
            font=Styles.get_font(self.font_size, "body"),
            text_color=Styles.COLOR_TEXT_SECONDARY,
            wraplength=400,
            justify="left",
            anchor="w"
        )
        self.lbl_progress_desc.pack(anchor="w", padx=(32, 4),  pady=(0,12))
        
        summary_frame = ctk.CTkFrame(
            desc_col,
            fg_color="transparent"
        )
        summary_frame.pack(anchor="w",padx=(110,0), pady=(22,0))

        self.lbl_completed_badge = ctk.CTkLabel(
            summary_frame,
            text="✔ Completed : 0",
            font=Styles.get_font(self.font_size, "body", bold=True),
            text_color="#34C759"
        )
        self.lbl_completed_badge.pack(anchor="w", pady=14)

        self.lbl_pending_badge = ctk.CTkLabel(
            summary_frame,
            text="⏳ Pending : 0",
            font=Styles.get_font(self.font_size, "body", bold=True),
            text_color="#FF9500"
        )
        self.lbl_pending_badge.pack(anchor="w", pady=14)

        self.lbl_success_badge = ctk.CTkLabel(
            summary_frame,
            text="🎯 Success Rate : 0%",
            font=Styles.get_font(self.font_size, "body", bold=True),
            text_color=self.accent["main"]
        )
        self.lbl_success_badge.pack(anchor="w", pady=14)        


    def _build_right_section(self):
        right_container = ctk.CTkFrame(self, fg_color="transparent")
        right_container.grid(row=0, column=1, sticky="nsew", padx=(16, 0), pady=0)

        # Date & Clock Card
        time_card = ctk.CTkFrame(
            right_container,
            fg_color=Styles.COLOR_BG_CARD,
            corner_radius=Styles.CORNER_RADIUS_CARD,
            border_color=Styles.COLOR_BORDER,
            border_width=1,
            height=130
        )
        time_card.pack(fill="x", pady=(0, 24))
        time_card.pack_propagate(False)

        # Clock Text
        self.lbl_clock = ctk.CTkLabel(
            time_card,
            text="00:00:00 AM",
            font=("Inter", 26, "bold"),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        self.lbl_clock.pack(anchor="w", padx=24, pady=(20, 4))

        # Date Text
        self.lbl_date = ctk.CTkLabel(
            time_card,
            text="Monday, 20 July 2026",
            font=Styles.get_font(self.font_size, "body", bold=True),
            text_color=self.accent["main"]
        )
        self.lbl_date.pack(anchor="w", padx=24)

        # Recent Activity Card
        activity_card = ctk.CTkFrame(
            right_container,
            fg_color=Styles.COLOR_BG_CARD,
            corner_radius=Styles.CORNER_RADIUS_CARD,
            border_color=Styles.COLOR_BORDER,
            border_width=1
        )
        activity_card.pack(fill="both", expand=True)

        lbl_act_title = ctk.CTkLabel(
            activity_card,
            text="Recent Activity",
            font=Styles.get_font(self.font_size, "header", bold=True),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        lbl_act_title.pack(anchor="w", padx=24, pady=(24, 16))

        # Scrollable container for activities
        self.activities_scroll = ctk.CTkScrollableFrame(
            activity_card,
            fg_color="transparent",
            scrollbar_button_color=Styles.COLOR_BORDER,
            scrollbar_button_hover_color=Styles.COLOR_BORDER_HOVER
        )
        self.activities_scroll.pack(fill="both", expand=True, padx=12, pady=(0, 16))

        # Default empty message placeholder inside scroll
        self.lbl_no_activity = ctk.CTkLabel(
            self.activities_scroll,
            text="No actions logged this session.",
            font=Styles.get_font(self.font_size, "caption"),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        self.lbl_no_activity.pack(pady=40)

    def _create_stat_card(self, parent, title, value, accent_color):
        card = ctk.CTkFrame(
            parent,
            fg_color=Styles.COLOR_BG_CARD,
            corner_radius=Styles.CORNER_RADIUS_CARD,
            border_color=Styles.COLOR_BORDER,
            border_width=1,
            height=100
        )
        card.pack_propagate(False)

        lbl_val = ctk.CTkLabel(
            card,
            text=value,
            font=("Inter", 28, "bold"),
            text_color=accent_color
        )
        lbl_val.pack(anchor="w", padx=20, pady=(18, 0))


        icon = "📋"

        if title == "Completed":
            icon = "✔"

        elif title == "Pending":
            icon = "⏳"

        lbl_icon = ctk.CTkLabel(
            card,
            text=icon,
            font=("Segoe UI Emoji", 18),
            text_color=accent_color
        )

        lbl_icon.place(relx=0.88, y=22, anchor="center")

        lbl_tit = ctk.CTkLabel(
            card,
            text=title,
            font=Styles.get_font(self.font_size, "caption", bold=True),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        lbl_tit.pack(anchor="w", padx=20, pady=(2, 10))

        # Store elements in the card for configuration updates
        card._lbl_val = lbl_val
        card._lbl_tit = lbl_tit
        return card

    def update_clock(self):
        """Recursively fires every second to refresh date and time."""
        now = datetime.now()
        time_str = now.strftime("%I:%M:%S %p")
        date_str = now.strftime("%A, %d %B %Y")
        
        self.lbl_clock.configure(text=time_str)
        self.lbl_date.configure(text=date_str)
        
        # Schedule next tick in 1000ms
        self.after(1000, self.update_clock)

    def update_statistics(self, tasks):
        """Recalculates counts, updates graphs and progress rings."""
        total = len(tasks)
        completed = sum(1 for t in tasks if t["completed"])
        pending = total - completed
        
        # Update text counts
        self.card_total._lbl_val.configure(text=str(total))
        self.card_completed._lbl_val.configure(text=str(completed))
        self.card_pending._lbl_val.configure(text=str(pending))
        
        # Calculate percentage
        percent = (completed / total * 100) if total > 0 else 0.0
        self.progress_ring.set_progress(percent)
        
        # Update progress labels
        self.lbl_progress_percent.configure(text=f"{int(percent)}% Complete")
        
        if total == 0:
            desc = "No tasks created yet. Add new assignments to build momentum!"
        elif percent == 100:
            desc = "Outstanding job! You've checked off every single item on your list."
        elif percent >= 75:
            desc = "Almost there! Keep going to clear the remainder of your tasks."
        elif percent >= 50:
            desc = "Halfway done. You are making steady progress today."
        else:
            desc = "Keep chipping away! Small actions build up to large achievements."
            
        self.lbl_progress_desc.configure(text=desc)

        self.lbl_completed_badge.configure(
            text=f"✔ Completed : {completed}"
        )

        self.lbl_pending_badge.configure(
            text=f"⏳ Pending : {pending}"
        )

        self.lbl_success_badge.configure(
            text=f"🎯 Success Rate : {int(percent)}%"
        )

    def log_activity(self, action_type, details):
        """Pushes an activity event into the sidebar activity scroll log."""
        # Remove placeholder
        if self.lbl_no_activity.winfo_exists():
            self.lbl_no_activity.destroy()

        now = datetime.now().strftime("%H:%M")
        
        # Action labels look like: [14:32] Added: Finish presentation
        # emoji = "➕" if action_type == "Add" else "🗑️" if action_type == "Delete" else "✅" if action_type == "Complete" else "✏️"
        # text = f"{emoji} {details} ({now})"

        # Action icon and color
        if action_type == "Add":
            icon = "➕"
            icon_color = "#007AFF"       # Blue

        elif action_type == "Delete":
            icon = "🗑️"
            icon_color = "#FF3B30"       # Red

        elif action_type == "Complete":
            icon = "✅"
            icon_color = "#34C759"       # Green

        else:
            icon = "✏️"
            icon_color = "#FF9500"       # Orange

        # Visual pill for activity
        act_pill = ctk.CTkFrame(
            self.activities_scroll,
            fg_color=Styles.COLOR_BG_MAIN,
            corner_radius=12,
            height=40
        )
        act_pill.pack(fill="x", pady=4, padx=4)
        act_pill.pack_propagate(False)

        # lbl = ctk.CTkLabel(
        #     act_pill,
        #     text=text,
        #     font=Styles.get_font(self.font_size, "caption"),
        #     text_color=Styles.COLOR_TEXT_PRIMARY,
        #     anchor="w"
        # )
        # lbl.pack(fill="both", expand=True, padx=12)

        # Colored icon
        icon_label = ctk.CTkLabel(
            act_pill,
            text=icon,
            font=("Segoe UI Emoji", 16),
            text_color=icon_color
        )
        icon_label.pack(
            side="left",
            padx=(12, 6)
        )

        # Activity text
        text_label = ctk.CTkLabel(
            act_pill,
            text=f"{details} ({now})",
            font=Styles.get_font(self.font_size, "caption"),
            text_color=Styles.COLOR_TEXT_PRIMARY,
            anchor="w"
        )
        text_label.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 12)
        )

        # Auto scroll to bottom
        # Wait a tick for rendering then scroll
        self.after(50, lambda: self.activities_scroll._parent_canvas.yview_moveto(1.0))

    def refresh_styles(self):
        """Refreshes font sizes, theme configurations from settings changes."""
        self.font_size = self.controller.settings_manager.get("font_size")
        self.accent_name = self.controller.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])

        # Update card colors
        self.card_total._lbl_val.configure(text_color=self.accent["main"])
        self.progress_ring.refresh_theme()
        self.lbl_progress_percent.configure(
            text_color=self.accent["main"],
            font=Styles.get_font(self.font_size, "title", bold=True)
        )
        self.lbl_date.configure(
            text_color=self.accent["main"],
            font=Styles.get_font(self.font_size, "body", bold=True)
        )
        self.lbl_welcome.configure(font=Styles.get_font(self.font_size, "title", bold=True))
        
        self.card_total._lbl_tit.configure(font=Styles.get_font(self.font_size, "caption", bold=True))
        self.card_completed._lbl_tit.configure(font=Styles.get_font(self.font_size, "caption", bold=True))
        self.card_pending._lbl_tit.configure(font=Styles.get_font(self.font_size, "caption", bold=True))
        
        self.lbl_progress_desc.configure(font=Styles.get_font(self.font_size, "body"))

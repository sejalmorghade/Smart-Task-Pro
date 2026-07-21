import customtkinter as ctk
from datetime import datetime
from ui.styles import Styles
from ui.dialogs import TaskDialog, ConfirmationDialog

class TaskCard(ctk.CTkFrame):
    """
    A premium card displaying task information, including state checkbox,
    priority indicator, category pill, due date status, and direct edit/delete actions.
    Supports right-click context menus and double-click editing.
    """
    def __init__(self, parent, task, app_controller):
        # Determine theme based background card colors
        super().__init__(
            parent,
            fg_color=Styles.COLOR_BG_CARD,
            corner_radius=Styles.CORNER_RADIUS_CARD,
            border_color=Styles.COLOR_BORDER,
            border_width=1,
            height=85
        )
        self.task = task
        self.controller = app_controller
        self.font_size = self.controller.settings_manager.get("font_size")
        
        # Configure layout sizing
        self.pack_propagate(False)

        # Handle hover styling
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

        # Right-click context menu bind
        self.bind("<Button-3>", self._show_context_menu)
        # Double click to edit
        self.bind("<Double-Button-1>", self._on_double_click)

        self._build_card()

    def _build_card(self):
        accent_name = self.controller.settings_manager.get("accent_color")
        accent = Styles.ACCENTS.get(accent_name, Styles.ACCENTS["Blue"])

        # Checkbox for quick completion toggle
        check_var = ctk.BooleanVar(value=self.task["completed"])
        self.checkbox = ctk.CTkCheckBox(
            self,
            text="",
            variable=check_var,
            width=24,
            checkbox_width=22,
            checkbox_height=22,
            corner_radius=6,
            border_color=Styles.COLOR_BORDER_HOVER,
            hover_color=accent["hover"],
            checkmark_color="#FFFFFF",
            fg_color=accent["main"],
            command=self._on_toggle
        )
        self.checkbox.pack(side="left", padx=(16, 8))

        # Main Info area
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, padx=4, pady=10)

        # Title Label
        title_font = Styles.get_font(self.font_size, "body", bold=True)
        title_color = Styles.COLOR_TEXT_PRIMARY
        
        # If task is completed, style title text with strikethrough/gray
        if self.task["completed"]:
            title_color = Styles.COLOR_TEXT_SECONDARY

        # Sub-container for event bindings to work on child widgets
        self.lbl_title = ctk.CTkLabel(
            info_frame,
            text=self.task["title"],
            font=title_font,
            text_color=title_color,
            anchor="w"
        )
        self.lbl_title.pack(fill="x", anchor="w", pady=(0, 4))
        
        # Tag Metadata Sub-row
        tags_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        tags_frame.pack(fill="x", anchor="w")

        # Category Pill
        cat_styles = Styles.CATEGORY_COLORS.get(self.task["category"], Styles.CATEGORY_COLORS["Other"])
        cat_pill = ctk.CTkFrame(
            tags_frame,
            fg_color=cat_styles["bg"],
            corner_radius=6,
            height=20
        )
        cat_pill.pack(side="left", padx=(0, 8))
        cat_pill.pack_propagate(False)
        
        lbl_cat = ctk.CTkLabel(
            cat_pill,
            text=self.task["category"].upper(),
            font=Styles.get_font(self.font_size, "caption", bold=True),
            text_color=cat_styles["text"]
        )
        lbl_cat.pack(padx=6, fill="both", expand=True)

        # Priority Badge
        pri_styles = Styles.PRIORITY_COLORS.get(self.task["priority"], Styles.PRIORITY_COLORS["Low"])
        pri_badge = ctk.CTkFrame(
            tags_frame,
            fg_color=pri_styles["bg"],
            border_color=pri_styles["border"],
            border_width=1,
            corner_radius=6,
            height=20
        )
        pri_badge.pack(side="left", padx=(0, 8))
        pri_badge.pack_propagate(False)

        lbl_pri = ctk.CTkLabel(
            pri_badge,
            text=f"{Styles.ICONS['priority']} {self.task['priority']}",
            font=Styles.get_font(self.font_size, "caption", bold=True),
            text_color=pri_styles["text"]
        )
        lbl_pri.pack(padx=6, fill="both", expand=True)

        # Due Date indicator
        due_date_obj = datetime.strptime(self.task["due_date"], "%Y-%m-%d").date()
        today = datetime.now().date()
        
        # If overdue and pending, highlight in red
        is_overdue = due_date_obj < today and not self.task["completed"]
        date_color = "#FF3B30" if is_overdue else Styles.COLOR_TEXT_SECONDARY
        date_bold = True if is_overdue else False

        date_text = f"{Styles.ICONS['calendar']} {self.task['due_date']}"
        if is_overdue:
            date_text += " (OVERDUE)"

        self.lbl_date = ctk.CTkLabel(
            tags_frame,
            text=date_text,
            font=Styles.get_font(self.font_size, "caption", bold=date_bold),
            text_color=date_color
        )
        self.lbl_date.pack(side="left")

        # Action Buttons container (visible on hover or persistently for ease of use)
        self.action_frame = ctk.CTkFrame(self, fg_color=Styles.COLOR_BG_CARD, corner_radius=Styles.CORNER_RADIUS_CARD)
        self.action_frame.pack(side="right", fill="x", padx=(8, 16))

        # Edit button
        self.btn_edit = ctk.CTkButton(
            self.action_frame,
            text=Styles.ICONS["edit"],
            font=Styles.get_font(self.font_size, "body", bold=True),
            width=90,
            height=39,
            corner_radius=8,
            fg_color=("#EAF2FF", "#1E3A5F"),
            text_color=("#007AFF", "#5AA9FF"),
            hover_color=("#D6E8FF", "#2A4F7A"),
            command=self._on_edit
        )
        self.btn_edit.pack(side="left", padx=16)

        # Delete button
        self.btn_delete = ctk.CTkButton(
            self.action_frame,
            text=f"     {Styles.ICONS['delete']}",
            font=Styles.get_font(self.font_size, "body", bold=True),
            width=90,
            height=39,
            corner_radius=8,
            fg_color=("#FFF0F0", "#4A1A1A"),
            text_color=("#FF3B30", "#FF6B61"),
            hover_color=("#FFD6D6", "#632222"),
            command=self._on_delete
        )
        self.btn_delete.pack(side="left", padx=2)

        # Propagate click bindings to child widgets for seamless card interactions
        for widget in [info_frame, tags_frame, self.lbl_title, self.lbl_date, cat_pill, lbl_cat, pri_badge, lbl_pri]:
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)
            widget.bind("<Button-3>", self._show_context_menu)
            widget.bind("<Double-Button-1>", self._on_double_click)

    def _on_enter(self, e):
        self.configure(border_color=Styles.COLOR_BORDER_HOVER)

    def _on_leave(self, e):
        self.configure(border_color=Styles.COLOR_BORDER)

    def _on_toggle(self):
        new_val = self.checkbox.get()
        self.controller.toggle_task_complete(self.task["id"], new_val)

    def _on_edit(self):
        self.controller.open_edit_task_dialog(self.task)

    def _on_delete(self):
        self.controller.confirm_delete_task(self.task)

    def _on_double_click(self, e):
        self._on_edit()

    def _show_context_menu(self, e):
        # Trigger context menu display on parent view container
        self.controller.show_context_menu(self.task, e.x_root, e.y_root)


class TaskList(ctk.CTkFrame):
    """
    Main display panel list of tasks. Features search bar, filters 
    (status, category, priority), sorting criteria, and scrollable container.
    """
    def __init__(self, parent, controller, filter_mode="all"):
        super().__init__(
            parent,
            fg_color="transparent"
        )
        self.parent = parent
        self.controller = controller
        
        # 'all', 'completed', or 'pending' view mode filters
        self.filter_mode = filter_mode 

        self.font_size = controller.settings_manager.get("font_size")
        self.accent_name = controller.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])

        self._build_ui()
        self.active_context_menu = None

    def _build_ui(self):
        # Top Search / Action Bar
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.pack(fill="x", pady=(0, 16))

        # Title/Header depending on filter mode
        titles = {
            "all": "All Tasks",
            "completed": "Completed Tasks",
            "pending": "Pending Tasks"
        }
        self.lbl_view_title = ctk.CTkLabel(
            top_bar,
            text=titles.get(self.filter_mode, "Tasks"),
            font=Styles.get_font(self.font_size, "title", bold=True),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        self.lbl_view_title.pack(side="left")

        # Add Task Button
        self.btn_add_task = ctk.CTkButton(
            top_bar,
            text=f"{Styles.ICONS['add']} Add Task",
            font=Styles.get_font(self.font_size, "body", bold=True),
            fg_color=self.accent["main"],
            hover_color=self.accent["hover"],
            text_color="#FFFFFF",
            height=38,
            corner_radius=Styles.CORNER_RADIUS_BUTTON,
            command=self.controller.open_add_task_dialog
        )
        self.btn_add_task.pack(side="right", padx=(12, 0))

        # Search Bar entry
        search_frame = ctk.CTkFrame(
            top_bar, 
            width=360,
            height=50,
            corner_radius=Styles.CORNER_RADIUS_ENTRY,
            border_color=Styles.COLOR_BORDER,
            border_width=1.5,
            fg_color=Styles.COLOR_BG_CARD
        )
        search_frame.pack(side="right", fill="y", padx=0, expand="True")
        search_frame.pack_propagate(False)

        # Simple label representing search icon
        lbl_search_ico = ctk.CTkLabel(
            search_frame,
            text=f"  {Styles.ICONS['search']} ",
            font=ctk.CTkFont(size=22),
            text_color=self.accent["main"]
        )
        lbl_search_ico.pack(side="left",  padx=(5, 0))

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search tasks...",
            font=Styles.get_font(self.font_size, "body"),
            border_width=0,
            fg_color="transparent",
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        self.search_entry.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=(4, 4))
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh_task_list())

        # Filtering / Sorting Controls Bar
        filters_bar = ctk.CTkFrame(
            self,
            fg_color=Styles.COLOR_BG_CARD,
            corner_radius=Styles.CORNER_RADIUS_CARD,
            border_color=Styles.COLOR_BORDER,
            border_width=1,
            height=54
        )
        filters_bar.pack(fill="x", pady=(0, 16))
        filters_bar.pack_propagate(False)

        # Filters Labels & ComboBoxes
        # Category Filter
        lbl_f_cat = ctk.CTkLabel(
            filters_bar,
            text="Category:",
            font=Styles.get_font(self.font_size, "caption", bold=True),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        lbl_f_cat.pack(side="left", padx=(16, 6))

        self.combo_f_cat = ctk.CTkComboBox(
            filters_bar,
            values=["All", "Personal", "Work", "Study", "Other"],
            width=110,
            height=28,
            font=Styles.get_font(self.font_size, "body"),
            corner_radius=6,
            border_color=Styles.COLOR_BORDER,
            fg_color=Styles.COLOR_BG_MAIN,
            state="readonly",
            command=lambda v: self.refresh_task_list()
        )
        self.combo_f_cat.pack(side="left")
        self.combo_f_cat.set("All")

        # Priority Filter
        lbl_f_pri = ctk.CTkLabel(
            filters_bar,
            text="Priority:",
            font=Styles.get_font(self.font_size, "caption", bold=True),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        lbl_f_pri.pack(side="left", padx=(16, 6))

        self.combo_f_pri = ctk.CTkComboBox(
            filters_bar,
            values=["All", "High", "Medium", "Low"],
            width=100,
            height=28,
            font=Styles.get_font(self.font_size, "body"),
            corner_radius=6,
            border_color=Styles.COLOR_BORDER,
            fg_color=Styles.COLOR_BG_MAIN,
            state="readonly",
            command=lambda v: self.refresh_task_list()
        )
        self.combo_f_pri.pack(side="left")
        self.combo_f_pri.set("All")

        # Sort Order
        lbl_f_sort = ctk.CTkLabel(
            filters_bar,
            text="Sort By:",
            font=Styles.get_font(self.font_size, "caption", bold=True),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        lbl_f_sort.pack(side="left", padx=(16, 6))

        self.combo_f_sort = ctk.CTkComboBox(
            filters_bar,
            values=["Due Date", "Priority", "Date Created", "Alphabetical"],
            width=130,
            height=28,
            font=Styles.get_font(self.font_size, "body"),
            corner_radius=6,
            border_color=Styles.COLOR_BORDER,
            fg_color=Styles.COLOR_BG_MAIN,
            state="readonly",
            command=lambda v: self.refresh_task_list()
        )
        self.combo_f_sort.pack(side="left")
        self.combo_f_sort.set("Due Date")

        # Scrollable Task Card list
        self.scroll_container = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Styles.COLOR_BORDER,
            scrollbar_button_hover_color=Styles.COLOR_BORDER_HOVER
        )
        self.scroll_container.pack(fill="both", expand=True)

        # Bind simple clicks on container to hide context menus
        self.scroll_container.bind("<Button-1>", self.close_context_menu)

    def refresh_task_list(self):
        """Re-reads task models from DB, filters, sorts, and redraws components."""
        # Clean current children inside scroll
        for widget in self.scroll_container.winfo_children():
            widget.destroy()

        self.close_context_menu()

        # Query base tasks from DB
        tasks = self.controller.db.get_all_tasks()

        # Apply View Mode filters (All, Completed, Pending)
        if self.filter_mode == "completed":
            tasks = [t for t in tasks if t["completed"]]
        elif self.filter_mode == "pending":
            tasks = [t for t in tasks if not t["completed"]]

        # Apply Category filters
        cat_filter = self.combo_f_cat.get()
        if cat_filter != "All":
            tasks = [t for t in tasks if t["category"] == cat_filter]

        # Apply Priority filters
        pri_filter = self.combo_f_pri.get()
        if pri_filter != "All":
            tasks = [t for t in tasks if t["priority"] == pri_filter]

        # Apply Search queries
        search_query = self.search_entry.get().strip().lower()
        if search_query:
            tasks = [t for t in tasks if search_query in t["title"].lower()]

        # Apply Sorting logic
        sort_by = self.combo_f_sort.get()
        if sort_by == "Due Date":
            tasks.sort(key=lambda x: x["due_date"])
        elif sort_by == "Priority":
            # High=0, Medium=1, Low=2
            pri_map = {"High": 0, "Medium": 1, "Low": 2}
            tasks.sort(key=lambda x: pri_map.get(x["priority"], 2))
        elif sort_by == "Date Created":
            tasks.sort(key=lambda x: x["created_at"])
        elif sort_by == "Alphabetical":
            tasks.sort(key=lambda x: x["title"].lower())

        # Render empty placeholder if list is empty
        if not tasks:
            placeholder = ctk.CTkLabel(
                self.scroll_container,
                text="No tasks matching current filter criteria found.",
                font=Styles.get_font(self.font_size, "body"),
                text_color=Styles.COLOR_TEXT_SECONDARY
            )
            placeholder.pack(pady=60)
            return

        # Render task card widgets
        for task in tasks:
            card = TaskCard(self.scroll_container, task, self.controller)
            card.pack(fill="x", pady=6, padx=4)

    def show_card_context_menu(self, task, x_root, y_root):
        """Displays floating modern context frame near clicked position."""
        self.close_context_menu()

        # Build custom Context Menu frame at root canvas levels
        # Converting screen coords to local coordinate positions inside main window
        local_x = x_root - self.winfo_rootx()
        local_y = y_root - self.winfo_rooty()

        self.active_context_menu = ctk.CTkFrame(
            self,
            fg_color=Styles.COLOR_BG_CARD,
            border_color=Styles.COLOR_BORDER,
            border_width=1,
            corner_radius=10,
            width=160,
            height=120
        )
        self.active_context_menu.place(x=local_x, y=local_y)
        self.active_context_menu.pack_propagate(False)

        # Context action options
        status_txt = "Mark Pending" if task["completed"] else "Mark Complete"
        actions = [
            (Styles.ICONS["edit"] + "  Edit Task", lambda: self._trigger_menu_action(self.controller.open_edit_task_dialog, task)),
            (Styles.ICONS["check"] + "  " + status_txt, lambda: self._trigger_menu_action(self.controller.toggle_task_complete, task["id"], not task["completed"])),
            (Styles.ICONS["delete"] + "  Delete Task", lambda: self._trigger_menu_action(self.controller.confirm_delete_task, task))
        ]

        for text, command in actions:
            btn = ctk.CTkButton(
                self.active_context_menu,
                text=text,
                font=Styles.get_font(self.font_size, "body"),
                anchor="w",
                fg_color="transparent",
                text_color=Styles.COLOR_TEXT_PRIMARY if "Delete" not in text else "#FF3B30",
                hover_color=("#E5E5EA", "#2C2C2E") if "Delete" not in text else ("#FFD6D6", "#4A1A1A"),
                height=34,
                corner_radius=6,
                command=command
            )
            btn.pack(fill="x", padx=6, pady=3)

        # Clicking outside should dismiss the menu
        self.controller.bind("<Button-1>", self.close_context_menu, add="+")

    def _trigger_menu_action(self, func, *args):
        self.close_context_menu()
        func(*args)

    def close_context_menu(self, e=None):
        if self.active_context_menu and self.active_context_menu.winfo_exists():
            self.active_context_menu.place_forget()
            self.active_context_menu.destroy()
            self.active_context_menu = None

    def refresh_styles(self):
        """Update styles in search entry and buttons from settings manager changes."""
        self.font_size = self.controller.settings_manager.get("font_size")
        self.accent_name = self.controller.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])

        titles = {
            "all": "All Tasks",
            "completed": "Completed Tasks",
            "pending": "Pending Tasks"
        }
        self.lbl_view_title.configure(
            text=titles.get(self.filter_mode, "Tasks"),
            font=Styles.get_font(self.font_size, "title", bold=True)
        )
        self.btn_add_task.configure(
            font=Styles.get_font(self.font_size, "body", bold=True),
            fg_color=self.accent["main"],
            hover_color=self.accent["hover"]
        )
        self.search_entry.configure(font=Styles.get_font(self.font_size, "body"))
        
        # Combo boxes styling refresh
        for cb in [self.combo_f_cat, self.combo_f_pri, self.combo_f_sort]:
            cb.configure(font=Styles.get_font(self.font_size, "body"))
            
        self.refresh_task_list()

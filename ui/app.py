import customtkinter as ctk
from logic.database import Database
from logic.settings_manager import SettingsManager
from ui.styles import Styles
from ui.sidebar import Sidebar
from ui.dashboard import Dashboard
from ui.task_list import TaskList
from ui.settings_page import SettingsPage
from ui.about_page import AboutPage
from ui.dialogs import TaskDialog, ConfirmationDialog

class SmartTaskApp(ctk.CTk):
    """
    Main Application Window. Manages state orchestration, core routing,
    style updates, global shortcuts, and window fade-in animations.
    """
    def __init__(self, db: Database, settings_manager: SettingsManager):
        super().__init__()
        self.db = db
        self.settings_manager = settings_manager

        # Set title & size
        self.title("SmartTask Pro")
        self.geometry("1100x700")
        self.minimum_width = 960
        self.minimum_height = 600
        self.minsize(self.minimum_width, self.minimum_height)

        # Apply settings theme directly
        theme_val = self.settings_manager.get("theme")
        mode_map = {"Light": "light", "Dark": "dark", "System": "system"}
        ctk.set_appearance_mode(mode_map.get(theme_val, "light"))
        
        # Prevent default window rendering flicker by showing window after alpha fade
        self.attributes("-alpha", 0.0)

        # Style values
        self.accent_name = self.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])
        self.font_size = self.settings_manager.get("font_size")

        # Layout division
        self.sidebar = None
        self.main_container = None
        self.lbl_breadcrumb = None
        self.status_bar_lbl = None

        self.pages = {}
        self.active_page_frame = None

        self._setup_layout()
        self._register_pages()
        
        # Navigate to Dashboard initially
        self.show_page("dashboard")
        
        # Bind keyboard shortcuts
        self._bind_shortcuts()

        # Update initial bottom status bar stats
        self.update_status_bar()

        # Trigger smooth fade-in animation
        self.fade_in_window()

    def _setup_layout(self):
        # 1. Left Sidebar Navigation
        self.sidebar = Sidebar(self, on_navigate_callback=self.show_page)
        self.sidebar.pack(side="left", fill="y")

        # 2. Main Frame layout area (holds breadcrumbs, page frames, and status bar)
        self.right_frame = ctk.CTkFrame(
            self,
            fg_color=Styles.COLOR_BG_MAIN,
            corner_radius=0,
            border_width=0
        )
        self.right_frame.pack(side="right", fill="both", expand=True)

        # Top Header (Breadcrumb Navigation & Quick Actions)
        header_bar = ctk.CTkFrame(self.right_frame, fg_color="transparent", height=60)
        header_bar.pack(fill="x", padx=32, pady=(24, 0))
        header_bar.pack_propagate(False)

        # Breadcrumbs
        self.lbl_breadcrumb = ctk.CTkLabel(
            header_bar,
            text=f"Home  {Styles.ICONS['chevron_right']}  Dashboard",
            font=Styles.get_font(self.font_size, "body", bold=True),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        self.lbl_breadcrumb.pack(side="left")

        # Quick actions container (Right side of header)
        quick_actions = ctk.CTkFrame(header_bar, fg_color="transparent")
        quick_actions.pack(side="right", fill="y")

        # Quick Theme Toggle Button
        self.btn_theme_toggle = ctk.CTkButton(
            quick_actions,
            text="🌓 Theme",
            font=Styles.get_font(self.font_size, "body", bold=True),
            width=95,
            height=42,
            corner_radius=8,
            fg_color=self.accent["main"],
            text_color="white",
            border_color=Styles.COLOR_BORDER,
            border_width=1,
            hover_color=self.accent["hover"],
            command=self.toggle_theme
        )
        self.btn_theme_toggle.pack(side="right", padx=(10, 0))

        # Divider between Header and Main Content
        separator = ctk.CTkFrame(self.right_frame, height=1, fg_color=Styles.COLOR_BORDER)
        separator.pack(fill="x", padx=32, pady=(12, 16))

        # Main Page Container Frame
        self.main_container = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=32, pady=0)

        # Bottom Status Bar Frame
        status_bar = ctk.CTkFrame(
            self.right_frame,
            height=28,
            fg_color=Styles.COLOR_BG_CARD,
            corner_radius=0,
            border_color=Styles.COLOR_BORDER,
            border_width=1
        )
        status_bar.pack(fill="x", side="bottom", pady=0)
        status_bar.pack_propagate(False)

        self.status_bar_lbl = ctk.CTkLabel(
            status_bar,
            text="System Ready • Press Ctrl+N for Quick Task",
            font=Styles.get_font("Small", "caption"),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        self.status_bar_lbl.pack(side="left", padx=16, fill="y")

    def _register_pages(self):
        # Instantiate view frames dynamically
        self.pages["dashboard"] = Dashboard(self.main_container, self)
        self.pages["all_tasks"] = TaskList(self.main_container, self, "all")
        self.pages["completed"] = TaskList(self.main_container, self, "completed")
        self.pages["pending"] = TaskList(self.main_container, self, "pending")
        self.pages["settings"] = SettingsPage(self.main_container, self)
        self.pages["about"] = AboutPage(self.main_container, self)

    def show_page(self, page_name):
        """Switches active frame viewport with breadcrumb updating."""
        if self.active_page_frame:
            self.active_page_frame.pack_forget()

        self.sidebar.select_page(page_name)

        frame = self.pages.get(page_name)
        if frame:
            # Refresh contents dynamic tasks lists or dashboards statistics
            if isinstance(frame, TaskList):
                frame.refresh_task_list()
            elif isinstance(frame, Dashboard):
                frame.update_statistics(self.db.get_all_tasks())

            frame.pack(fill="both", expand=True)
            self.active_page_frame = frame

        # Update breadcrumbs text
        display_names = {
            "dashboard": "Dashboard",
            "all_tasks": "All Tasks",
            "completed": "Completed Tasks",
            "pending": "Pending Tasks",
            "settings": "Settings",
            "about": "About"
        }
        name = display_names.get(page_name, "App")
        self.lbl_breadcrumb.configure(text=f"Home  {Styles.ICONS['chevron_right']}  {name}")

    def fade_in_window(self):
        """Increases alpha transparency step-by-step to create smooth entrance animation."""
        alpha = self.attributes("-alpha")
        if alpha < 1.0:
            alpha += 0.05
            self.attributes("-alpha", min(1.0, alpha))
            self.after(12, self.fade_in_window)

    def _bind_shortcuts(self):
        self.bind("<Control-n>", lambda e: self.open_add_task_dialog())
        self.bind("<Control-N>", lambda e: self.open_add_task_dialog())
        
        # Shortcut to focus search entry
        self.bind("<Control-f>", self._focus_search)
        self.bind("<Control-F>", self._focus_search)

    def _focus_search(self, event):
        if isinstance(self.active_page_frame, TaskList):
            self.active_page_frame.search_entry.focus()

    def open_add_task_dialog(self):
        """Displays custom task dialog popup and persists state on save."""
        dialog = TaskDialog(self, title="Create New Task")
        self.wait_window(dialog)
        
        if dialog.result:
            try:
                task = self.db.add_task(
                    title=dialog.result["title"],
                    category=dialog.result["category"],
                    priority=dialog.result["priority"],
                    due_date=dialog.result["due_date"]
                )
                self.pages["dashboard"].log_activity("Add", f"Added: {task['title']}")
                self.refresh_current_view()
                self.update_status_bar()
            except ValueError as e:
                # Silently log errors
                pass

    def open_edit_task_dialog(self, task):
        """Displays custom editing dialog and overrides data on save."""
        dialog = TaskDialog(self, title="Edit Task Detail", task=task)
        self.wait_window(dialog)
        
        if dialog.result:
            try:
                self.db.update_task(
                    task_id=task["id"],
                    title=dialog.result["title"],
                    category=dialog.result["category"],
                    priority=dialog.result["priority"],
                    due_date=dialog.result["due_date"]
                )
                self.pages["dashboard"].log_activity("Edit", f"Edited: {dialog.result['title']}")
                self.refresh_current_view()
                self.update_status_bar()
            except ValueError:
                pass

    def confirm_delete_task(self, task):
        """Triggers customized modal confirmation box before deleting record."""
        dialog = ConfirmationDialog(
            self,
            title="Delete Task",
            message=f"Are you sure you want to delete '{task['title']}'? This action cannot be undone."
        )
        self.wait_window(dialog)
        
        if dialog.result:
            self.db.delete_task(task["id"])
            self.pages["dashboard"].log_activity("Delete", f"Deleted: {task['title']}")
            self.refresh_current_view()
            self.update_status_bar()

    def toggle_task_complete(self, task_id, is_completed):
        """Handles checklist checkbox check states instantly."""
        task = self.db.update_task(task_id, completed=is_completed)
        if task:
            act_type = "Complete" if is_completed else "Undo"
            act_txt = f"Completed: {task['title']}" if is_completed else f"Reopened: {task['title']}"
            self.pages["dashboard"].log_activity(act_type, act_txt)
            self.refresh_current_view()
            self.update_status_bar()

    def show_context_menu(self, task, x_root, y_root):
        """Redirects right click menus calls to TaskList panels."""
        if isinstance(self.active_page_frame, TaskList):
            self.active_page_frame.show_card_context_menu(task, x_root, y_root)

    def refresh_current_view(self):
        """Refreshes rendering on active view pane."""
        if self.active_page_frame:
            if isinstance(self.active_page_frame, TaskList):
                self.active_page_frame.refresh_task_list()
            elif isinstance(self.active_page_frame, Dashboard):
                self.active_page_frame.update_statistics(self.db.get_all_tasks())

    def update_status_bar(self):
        """Regenerates summary details string for bottom status panel."""
        tasks = self.db.get_all_tasks()
        total = len(tasks)
        completed = sum(1 for t in tasks if t["completed"])
        pending = total - completed
        
        status_text = f"Ready • Total: {total} | Completed: {completed} | Pending: {pending}"
        self.status_bar_lbl.configure(text=status_text)

    def toggle_theme(self):
        """Header button theme mode toggler helper."""
        current = self.settings_manager.get("theme")
        new_val = "Dark" if current == "Light" else "Light"
        self.settings_manager.set("theme", new_val)
        
        # Apply mode
        mode_map = {"Light": "light", "Dark": "dark"}
        ctk.set_appearance_mode(mode_map.get(new_val, "light"))
        
        # Force redraw frames elements backgrounds
        self.refresh_ui_styles()
        
        # Sync values in settings page checkboxes
        if "settings" in self.pages:
            self.pages["settings"].theme_selector.set(new_val)

    def update_setting(self, key, value):
        """Writes parameter config key and propagates settings changes."""
        self.settings_manager.set(key, value)

    def refresh_ui_styles(self):
        """Traverses views and updates active palette highlights."""
        self.accent_name = self.settings_manager.get("accent_color")
        self.accent = Styles.ACCENTS.get(self.accent_name, Styles.ACCENTS["Blue"])
        self.font_size = self.settings_manager.get("font_size")

        # Main window changes
        self.lbl_breadcrumb.configure(font=Styles.get_font(self.font_size, "body", bold=True))
        self.btn_theme_toggle.configure(font=Styles.get_font(self.font_size, "caption", bold=True))

        # Propagate changes to side bar navigation layout
        self.sidebar.refresh_styles()

        # Propagate updates to all panel widgets
        for page in self.pages.values():
            if hasattr(page, "refresh_styles"):
                page.refresh_styles()

        self.refresh_current_view()

import tkinter as tk
import customtkinter as ctk
from tkcalendar import DateEntry
from datetime import datetime
from ui.styles import Styles

class ModernDialog(ctk.CTkToplevel):
    """Base class for modern styled modal dialogs in CustomTkinter."""
    def __init__(self, parent, title="Dialog", width=400, height=300):
        super().__init__(parent)
        self.parent = parent
        self.title(title)
        
        # Configure window behavior
        self.transient(parent)
        self.grab_set()
        self.resizable(False, False)
        
        # Windows system styling to hide title bar icons if possible
        self.attributes("-toolwindow", True)
        
        # Dimensions
        self.dialog_width = width
        self.dialog_height = height
        
        # Center the window relative to parent
        self.center_on_parent()
        
        # Frame container
        self.container = ctk.CTkFrame(
            self, 
            fg_color=Styles.COLOR_BG_CARD,
            corner_radius=Styles.CORNER_RADIUS_CARD,
            border_color=Styles.COLOR_BORDER,
            border_width=1
        )
        self.container.pack(fill="both", expand=True, padx=4, pady=4)
        
        # Binding escape key to close
        self.bind("<Escape>", lambda e: self.on_cancel())
        self.protocol("WM_DELETE_WINDOW", self.on_cancel)
        
        # Theme adjustments
        accent = parent.settings_manager.get("accent_color")
        self.theme_accent = Styles.ACCENTS.get(accent, Styles.ACCENTS["Blue"])

    def center_on_parent(self):
        self.update_idletasks()
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        x = parent_x + (parent_width // 2) - (self.dialog_width // 2)
        y = parent_y + (parent_height // 2) - (self.dialog_height // 2)
        
        self.geometry(f"{self.dialog_width}x{self.dialog_height}+{x}+{y}")

    def on_cancel(self):
        self.destroy()


class TaskDialog(ModernDialog):
    """Dialog for creating and editing tasks with date picker and options."""
    def __init__(self, parent, title="Add Task", task=None):
        super().__init__(parent, title=title, width=550, height=550)
        self.task = task
        self.result = None
        
        # Load settings defaults
        default_cat = parent.settings_manager.get("default_category")
        default_pri = parent.settings_manager.get("default_priority")
        font_size = parent.settings_manager.get("font_size")

        # Initial fields values
        self.init_title = task["title"] if task else ""
        self.init_cat = task["category"] if task else default_cat
        self.init_pri = task["priority"] if task else default_pri
        self.init_date = datetime.strptime(task["due_date"], "%Y-%m-%d") if task else datetime.now()

        # Layout Setup
        # Title Label
        lbl_title = ctk.CTkLabel(
            self.container, 
            text=title, 
            font=Styles.get_font(font_size, "title", bold=True),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        lbl_title.pack(anchor="w", padx=24, pady=(24, 16))

        # Task Name Entry
        lbl_task_name = ctk.CTkLabel(
            self.container, 
            text="Task Name", 
            font=Styles.get_font(font_size, "caption", bold=True),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        lbl_task_name.pack(anchor="w", padx=24, pady=(8, 4))
        
        self.entry_name = ctk.CTkEntry(
            self.container,
            placeholder_text="What needs to be done?",
            font=Styles.get_font(font_size, "body"),
            height=40,
            corner_radius=Styles.CORNER_RADIUS_ENTRY,
            border_color=Styles.COLOR_BORDER,
            fg_color=Styles.COLOR_BG_MAIN,
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        self.entry_name.pack(fill="x", padx=24, pady=(0, 12))
        self.entry_name.insert(0, self.init_title)
        self.entry_name.focus()

        # Category and Priority row
        row_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        row_frame.pack(fill="x", padx=24, pady=0)

        # Category Section
        cat_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        cat_frame.pack(side="left", fill="x", expand=True, padx=(0,10)) # Custom padding below
        
        lbl_cat = ctk.CTkLabel(
            cat_frame, 
            text="Category", 
            font=Styles.get_font(font_size, "caption", bold=True),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        lbl_cat.pack(anchor="w", pady=(0, 4))

        self.combo_cat = ctk.CTkComboBox(
            cat_frame,
            values=["Personal", "Work", "Study", "Other"],
            font=Styles.get_font(font_size, "body"),
            height=36,
            corner_radius=Styles.CORNER_RADIUS_ENTRY,
            border_color=Styles.COLOR_BORDER,
            fg_color=Styles.COLOR_BG_MAIN,
            text_color=Styles.COLOR_TEXT_PRIMARY,
            state="readonly"
        )
        self.combo_cat.pack(fill="x")
        self.combo_cat.set(self.init_cat)

        # Priority Section
        pri_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        pri_frame.pack(side="right", fill="x", expand=True, padx=(12, 0))

        lbl_pri = ctk.CTkLabel(
            pri_frame, 
            text="Priority", 
            font=Styles.get_font(font_size, "caption", bold=True),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        lbl_pri.pack(anchor="w", pady=(0, 4))

        self.combo_pri = ctk.CTkComboBox(
            pri_frame,
            values=["High", "Medium", "Low"],
            font=Styles.get_font(font_size, "body"),
            height=36,
            corner_radius=Styles.CORNER_RADIUS_ENTRY,
            border_color=Styles.COLOR_BORDER,
            fg_color=Styles.COLOR_BG_MAIN,
            text_color=Styles.COLOR_TEXT_PRIMARY,
            state="readonly"
        )
        self.combo_pri.pack(fill="x")
        self.combo_pri.set(self.init_pri)

        # Due Date Section
        lbl_date = ctk.CTkLabel(
            self.container, 
            text="Due Date", 
            font=Styles.get_font(font_size, "caption", bold=True),
            text_color=Styles.COLOR_TEXT_SECONDARY
        )
        lbl_date.pack(anchor="w", padx=24, pady=(12, 4))

        self.date_picker = DateEntry(
            self.container,
            width=18,
            datepattern="yyyy-mm-dd",
            font=Styles.get_font(font_size, "body"),
            background=self.theme_accent["main"],
            foreground="#FFFFFF",
            selectbackground=self.theme_accent["main"],
            selectforeground="#FFFFFF",
            bd=0,
            )
        self.date_picker.pack(fill="x", padx=24, pady=(0, 24))
        self.date_picker.set_date(self.init_date)

        # self.date_picker.pack(padx=24, pady=10)

        # # Frame to wrap the DateEntry widget beautifully
        # date_wrapper = ctk.CTkFrame(
        #     self.container, 
        #     height=38,
        #     corner_radius=Styles.CORNER_RADIUS_ENTRY,
        #     border_color=Styles.COLOR_BORDER,
        #     border_width=1,
        #     fg_color=Styles.COLOR_BG_MAIN
        # )
        # date_wrapper.pack(fill="x", padx=24, pady=(0, 24))
        # date_wrapper.pack_propagate(False)

        # # DateEntry widget inside wrapper
        # # Theming tkcalendar.DateEntry to look clean
        # is_dark = ctk.get_appearance_mode() == "Dark"
        # cal_bg = "#2C2C2E" if is_dark else "#FFFFFF"
        # cal_fg = "#FFFFFF" if is_dark else "#000000"
        # cal_head_bg = "#1C1C1E" if is_dark else "#F2F2F7"
        # cal_head_fg = "#FFFFFF" if is_dark else "#000000"
        # cal_sel_bg = self.theme_accent["main"]
        # cal_sel_fg = "#FFFFFF"

        # self.date_picker = DateEntry(
        #     date_wrapper,
        #     width=16,
        #     background=cal_head_bg,
        #     foreground=cal_head_fg,
        #     headersbackground=cal_head_bg,
        #     headersforeground=cal_head_fg,
        #     selectbackground=cal_sel_bg,
        #     selectforeground=cal_sel_fg,
        #     normalbackground=cal_bg,
        #     normalforeground=cal_fg,
        #     datepattern="yyyy-mm-dd",
        #     font=Styles.get_font(font_size, "body"),
        #     bd=0
        # )
        # # Pack inside wrapper with padding to simulate native alignment
        # self.date_picker.pack(side="left", fill="both", expand=True, padx=8, pady=4)
        # self.date_picker.set_date(self.init_date)

        # Action Buttons
        btn_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        btn_frame.pack(fill="x", side="bottom", padx=24, pady=24)

        btn_cancel = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            font=Styles.get_font(font_size, "body", bold=True),
            fg_color=("#E5E5EA", "#2C2C2E"),
            hover_color=("#D1D1D6", "#3A3A3C"),
            text_color=Styles.COLOR_TEXT_PRIMARY,
            height=40,
            corner_radius=Styles.CORNER_RADIUS_BUTTON,
            command=self.on_cancel
        )
        btn_cancel.pack(side="left", fill="x", expand=True, padx=(0, 6))

        btn_save = ctk.CTkButton(
            btn_frame,
            text="Save Task",
            font=Styles.get_font(font_size, "body", bold=True),
            fg_color=self.theme_accent["main"],
            hover_color=self.theme_accent["hover"],
            text_color="#FFFFFF",
            height=40,
            corner_radius=Styles.CORNER_RADIUS_BUTTON,
            command=self.on_save
        )
        btn_save.pack(side="right", fill="x", expand=True, padx=(6, 0))

    def on_save(self):
        title = self.entry_name.get().strip()
        if not title:
            # Show standard error label in dialog instead of crashing
            self.entry_name.configure(border_color="#FF3B30")
            return
            
        if hasattr(self, "date_picker"):
            due_date = self.date_picker.get_date().strftime("%Y-%m-%d")
        else:
            due_date = datetime.now().strftime("%Y-%m-%d")
        
        self.result = {
            "title": title,
            "category": self.combo_cat.get(),
            "priority": self.combo_pri.get(),
            "due_date": due_date
        }
        self.destroy()


class ConfirmationDialog(ModernDialog):
    """Custom confirmation dialog matching app design."""
    def __init__(self, parent, title="Confirm Action", message="Are you sure you want to proceed?"):
        super().__init__(parent, title=title, width=380, height=200)
        self.result = False
        
        font_size = parent.settings_manager.get("font_size")

        # Message Title
        lbl_title = ctk.CTkLabel(
            self.container, 
            text=title, 
            font=Styles.get_font(font_size, "header", bold=True),
            text_color=Styles.COLOR_TEXT_PRIMARY
        )
        lbl_title.pack(anchor="w", padx=24, pady=(20, 8))

        # Message Text
        lbl_msg = ctk.CTkLabel(
            self.container, 
            text=message, 
            font=Styles.get_font(font_size, "body"),
            text_color=Styles.COLOR_TEXT_SECONDARY,
            wraplength=330,
            justify="left"
        )
        lbl_msg.pack(anchor="w", padx=24, pady=(0, 20))

        # Actions
        btn_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        btn_frame.pack(fill="x", side="bottom", padx=24, pady=20)

        btn_cancel = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            font=Styles.get_font(font_size, "body", bold=True),
            fg_color=("#E5E5EA", "#2C2C2E"),
            hover_color=("#D1D1D6", "#3A3A3C"),
            text_color=Styles.COLOR_TEXT_PRIMARY,
            height=36,
            corner_radius=Styles.CORNER_RADIUS_BUTTON,
            command=self.on_cancel
        )
        btn_cancel.pack(side="left", fill="x", expand=True, padx=(0, 6))

        btn_confirm = ctk.CTkButton(
            btn_frame,
            text="Delete",
            font=Styles.get_font(font_size, "body", bold=True),
            fg_color="#FF3B30",
            hover_color="#C72C21",
            text_color="#FFFFFF",
            height=36,
            corner_radius=Styles.CORNER_RADIUS_BUTTON,
            command=self.on_confirm
        )
        btn_confirm.pack(side="right", fill="x", expand=True, padx=(6, 0))

    def on_confirm(self):
        self.result = True
        self.destroy()

import os
import sys
import logging
import tkinter as tk
from logic.database import Database
from logic.settings_manager import SettingsManager
from ui.app import SmartTaskApp

# Configure logging to handle system-level issues gracefully
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def main():
    """
    Bootstraps the configuration environment, initializes SQLite/JSON data stores,
    and runs the CustomTkinter event loop.
    """
    logger.info("Initializing SmartTask Pro Desktop Application...")

    # Ensure application directory contexts
    data_dir = "data"
    settings_dir = "settings"
    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(settings_dir, exist_ok=True)

    try:
        # Load logic layers
        db = Database(filepath=os.path.join(data_dir, "data.json"))
        settings_manager = SettingsManager(filepath=os.path.join(settings_dir, "settings.json"))

        # Launch UI Shell
        app = SmartTaskApp(db, settings_manager)
        
        logger.info("Application starting successfully. Running mainloop.")
        app.mainloop()

    except Exception as e:
        logger.critical(f"Unhandled crash in application lifecycle: {e}", exc_info=True)
        # Attempt to show a fallback native message box to warn user
        try:
            root = tk.Tk()
            root.withdraw()
            from tkinter import messagebox
            messagebox.showerror(
                "Launch Error",
                f"SmartTask Pro failed to initialize properly.\n\nError details: {e}\n\nPlease check requirements and run again."
            )
        except Exception:
            pass
        sys.exit(1)

if __name__ == "__main__":
    main()

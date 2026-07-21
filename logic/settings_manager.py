import os
import json
import logging

logger = logging.getLogger(__name__)

class SettingsManager:
    """
    Handles user configuration loading and saving.
    Supports themes, accents, sizes, and task defaults.
    """
    DEFAULT_SETTINGS = {
        "theme": "Light",              # Light, Dark, System
        "accent_color": "Blue",        # Blue, Purple, Green, Orange
        "font_size": "Medium",         # Small, Medium, Large
        "default_category": "Personal", # Personal, Work, Study, Other
        "default_priority": "Medium"    # Low, Medium, High
    }

    def __init__(self, filepath="settings/settings.json"):
        self.filepath = filepath
        self.settings = {}
        self._ensure_directory_exists()
        self.load_settings()

    def _ensure_directory_exists(self):
        directory = os.path.dirname(self.filepath)
        if directory and not os.path.exists(directory):
            try:
                os.makedirs(directory, exist_ok=True)
            except Exception as e:
                logger.error(f"Failed to create settings directory: {e}")

    def load_settings(self):
        """Loads settings from file. Resets to default on error or empty file."""
        if not os.path.exists(self.filepath):
            self.settings = dict(self.DEFAULT_SETTINGS)
            self.save_settings()
            return

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    self.settings = dict(self.DEFAULT_SETTINGS)
                    self.save_settings()
                    return
                
                loaded = json.loads(content)
                if not isinstance(loaded, dict):
                    raise ValueError("Settings must be a dictionary")
                
                # Fill missing settings with defaults
                self.settings = dict(self.DEFAULT_SETTINGS)
                for key, val in loaded.items():
                    if key in self.DEFAULT_SETTINGS:
                        self.settings[key] = val
        except (json.JSONDecodeError, ValueError, OSError) as e:
            logger.error(f"Error loading settings ({e}). Falling back to defaults.")
            self.settings = dict(self.DEFAULT_SETTINGS)
            self.save_settings()

    def save_settings(self):
        """Saves configuration settings to JSON file."""
        temp_filepath = f"{self.filepath}.tmp"
        try:
            self._ensure_directory_exists()
            with open(temp_filepath, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4)
            
            if os.path.exists(self.filepath):
                os.remove(self.filepath)
            os.rename(temp_filepath, self.filepath)
            return True
        except Exception as e:
            logger.error(f"Failed to save settings: {e}")
            if os.path.exists(temp_filepath):
                try:
                    os.remove(temp_filepath)
                except Exception:
                    pass
            return False

    def get(self, key):
        """Returns the setting value for the given key, falling back to default if not set."""
        return self.settings.get(key, self.DEFAULT_SETTINGS.get(key))

    def set(self, key, value):
        """Sets a configuration option and auto-saves."""
        if key in self.DEFAULT_SETTINGS:
            self.settings[key] = value
            self.save_settings()
            return True
        return False

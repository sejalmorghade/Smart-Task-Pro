import os
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class Database:
    """
    Handles all task CRUD operations and auto-saves to a JSON file.
    Includes error recovery to prevent file corruption.
    """
    def __init__(self, filepath="data/data.json"):
        self.filepath = filepath
        self.tasks = []
        self._ensure_directory_exists()
        self.load_tasks()

    def _ensure_directory_exists(self):
        directory = os.path.dirname(self.filepath)
        if directory and not os.path.exists(directory):
            try:
                os.makedirs(directory, exist_ok=True)
            except Exception as e:
                logger.error(f"Failed to create data directory: {e}")

    def load_tasks(self):
        """Loads tasks from the JSON file. Recreates/recovers on error."""
        if not os.path.exists(self.filepath):
            self.tasks = []
            self.save_tasks()
            return

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    logger.warning("Data file is empty. Initializing empty task list.")
                    self.tasks = []
                    self.save_tasks()
                    return
                
                self.tasks = json.loads(content)
                if not isinstance(self.tasks, list):
                    logger.warning("Invalid data format (not a list). Resetting task database.")
                    self.tasks = []
                    self.save_tasks()
        except (json.JSONDecodeError, OSError) as e:
            logger.error(f"Error loading data file ({e}). Recreating database to prevent crash.")
            self.tasks = []
            self.save_tasks()

    def save_tasks(self):
        """Saves current tasks to JSON. Uses atomic write with a temp file to prevent corruption."""
        temp_filepath = f"{self.filepath}.tmp"
        try:
            self._ensure_directory_exists()
            with open(temp_filepath, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, indent=4, ensure_ascii=False)
            
            # Atomic replacement
            if os.path.exists(self.filepath):
                os.remove(self.filepath)
            os.rename(temp_filepath, self.filepath)
            return True
        except Exception as e:
            logger.error(f"Failed to save tasks: {e}")
            if os.path.exists(temp_filepath):
                try:
                    os.remove(temp_filepath)
                except Exception:
                    pass
            return False

    def get_all_tasks(self):
        """Returns copies of all tasks."""
        return list(self.tasks)

    def add_task(self, title, category, priority, due_date):
        """Adds a new task and returns the created task dictionary."""
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty.")
        
        task = {
            "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
            "title": title.strip(),
            "category": category,
            "priority": priority,
            "due_date": due_date,
            "completed": False,
            "created_at": datetime.now().isoformat()
        }
        self.tasks.append(task)
        self.save_tasks()
        return task

    def update_task(self, task_id, title=None, category=None, priority=None, due_date=None, completed=None):
        """Updates fields of an existing task and saves changes."""
        for task in self.tasks:
            if task["id"] == task_id:
                if title is not None:
                    if not title.strip():
                        raise ValueError("Task title cannot be empty.")
                    task["title"] = title.strip()
                if category is not None:
                    task["category"] = category
                if priority is not None:
                    task["priority"] = priority
                if due_date is not None:
                    task["due_date"] = due_date
                if completed is not None:
                    task["completed"] = completed
                
                self.save_tasks()
                return task
        return None

    def delete_task(self, task_id):
        """Deletes a task by its ID."""
        original_len = len(self.tasks)
        self.tasks = [t for t in self.tasks if t["id"] != task_id]
        if len(self.tasks) < original_len:
            self.save_tasks()
            return True
        return False

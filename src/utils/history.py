import os
from datetime import datetime


HISTORY_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "history")


class ConversationHistory:
    def __init__(self):
        # Create history folder if it doesn't exist.
        os.makedirs(HISTORY_DIR, exist_ok=True)

        # Each session gets its own log file named by date and time.
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.log_path = os.path.join(HISTORY_DIR, f"session_{timestamp}.txt")

        # Write session header.
        with open(self.log_path, "w", encoding="utf-8") as f:
            f.write(f"=== Session started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n\n")

    def log(self, sender: str, message: str):
        """Append a message to the current session log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        line = f"[{timestamp}] {sender}: {message}\n"
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(line)

    def get_log_path(self) -> str:
        return self.log_path
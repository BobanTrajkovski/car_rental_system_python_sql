import csv
import datetime

class Logger:
    def __init__(self, action_log_path, error_log_path):
        self.action_log_path = action_log_path
        self.error_log_path = error_log_path

    def log_action(self, client_id, action, details):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with open(self.action_log_path, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([timestamp, client_id, action, details])
        except Exception as e:
            self.log_error(f"Failed to log action: {e}")

    def log_error(self, message):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.error_log_path, 'a') as f:
            f.write(f"[{timestamp}] ERROR: {message}\n")

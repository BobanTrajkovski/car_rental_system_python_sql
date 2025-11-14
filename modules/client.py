import re
from datetime import datetime

class Client:
    def __init__(self, db, logger):
        self.db = db
        self.logger = logger
        self.id = None
        self.name = None
        self.email = None
        self.phone = None

    def login(self, email_or_id):
        # Try to find client by email or ID
        query = """
        SELECT id, name, email, phone FROM clients
        WHERE email = ? OR id = ?
        """
        try:
            result = self.db.execute_query(query, (email_or_id, email_or_id), fetchone=True)
            if result:
                self.id, self.name, self.email, self.phone = result
                return self
            else:
                raise Exception("Client not found.")
        except Exception as e:
            self.logger.log_error(f"Login failed for {email_or_id}: {e}")
            raise Exception("Login failed.")

    def register(self):
        print("=== Register New Client ===")
        self.name = input("Name: ").strip()
        self.email = input("Email: ").strip()
        self.phone = input("Phone Number: ").strip()
        driver_license = input("Driver’s License (optional): ").strip()
        registration_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Validate email
        if not re.match(r"[^@]+@[^@]+\.[^@]+", self.email):
            raise Exception("Invalid email format.")

        # Insert new client
        query = """
        INSERT INTO clients (name, email, phone, driver_license, registration_date)
        VALUES (?, ?, ?, ?, ?)
        """
        try:
            self.db.execute_query(query, (self.name, self.email, self.phone, driver_license, registration_date), commit=True)
            # Retrieve inserted client ID
            query_id = "SELECT id FROM clients WHERE email = ?"
            result = self.db.execute_query(query_id, (self.email,), fetchone=True)
            if result:
                self.id = result[0]
                self.logger.log_action(self.id, "REGISTER", f"Registered new client {self.name}")
                return self
            else:
                raise Exception("Registration failed.")
        except Exception as e:
            self.logger.log_error(f"Registration failed for {self.email}: {e}")
            raise Exception("Registration failed.")

    def update_profile(self, client_id):
        print("=== Update Profile ===")
        new_name = input("New Name (leave blank to keep current): ").strip()
        new_email = input("New Email (leave blank to keep current): ").strip()
        new_phone = input("New Phone (leave blank to keep current): ").strip()

        # Fetch current client info
        query_get = "SELECT name, email, phone FROM clients WHERE id = ?"
        current = self.db.execute_query(query_get, (client_id,), fetchone=True)
        if not current:
            raise Exception("Client not found.")
        name, email, phone = current

        # Update only if provided
        if new_name == "":
            new_name = name
        if new_email == "":
            new_email = email
        else:
            # Validate email
            if not re.match(r"[^@]+@[^@]+\.[^@]+", new_email):
                raise Exception("Invalid email format.")
        if new_phone == "":
            new_phone = phone

        query_update = """
        UPDATE clients
        SET name = ?, email = ?, phone = ?
        WHERE id = ?
        """
        try:
            self.db.execute_query(query_update, (new_name, new_email, new_phone, client_id), commit=True)
            self.logger.log_action(client_id, "UPDATE_PROFILE", f"Updated profile info")
            print("Profile updated successfully.")
        except Exception as e:
            self.logger.log_error(f"Profile update failed for client {client_id}: {e}")
            raise Exception("Profile update failed.")

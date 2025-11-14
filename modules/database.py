import sqlite3

class Database:
    def __init__(self, db_path):
        self.db_path = db_path

    def connect(self):
        return sqlite3.connect(self.db_path)

    def execute_query(self, query, params=(), fetchone=False, fetchall=False, commit=False):
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            if commit:
                conn.commit()
            if fetchone:
                return cursor.fetchone()
            if fetchall:
                return cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Database error: {e}")
        finally:
            conn.close()

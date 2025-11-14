import sqlite3
import os

# Make sure database folder exists
os.makedirs('database', exist_ok=True)

conn = sqlite3.connect('database/data.db')
c = conn.cursor()

# Create clients table
c.execute('''
CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT NOT NULL,
    driver_license TEXT,
    registration_date TEXT NOT NULL
)
''')

# Create cars table
c.execute('''
CREATE TABLE IF NOT EXISTS cars (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model TEXT NOT NULL,
    brand TEXT NOT NULL,
    category TEXT NOT NULL,
    daily_rate REAL NOT NULL,
    is_rented INTEGER DEFAULT 0
)
''')

# Create rentals table
c.execute('''
CREATE TABLE IF NOT EXISTS rentals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL,
    car_id INTEGER NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT,
    total_cost REAL,
    status TEXT NOT NULL,
    FOREIGN KEY(client_id) REFERENCES clients(id),
    FOREIGN KEY(car_id) REFERENCES cars(id)
)
''')

conn.commit()

# Insert initial cars if table is empty
c.execute('SELECT COUNT(*) FROM cars')
count = c.fetchone()[0]

if count == 0:
    cars = [
        ('3', 'Mazda', 'Hatchback', 45.0, 0),
        ('Civic', 'Honda', 'Sedan', 40.0, 0),
        ('Corolla', 'Toyota', 'Sedan', 35.0, 0),
        ('GLK', 'Mercedes', 'SUV', 140.0, 0),
        ('M3', 'BMW', 'Sports', 190.0, 0),
        ('Miata', 'Mazda', 'Sports', 100.0, 0),
        ('S3', 'Audi', 'Sports', 110.0, 0),
        ('Cayenne', 'Porsche', 'Sports/SUV', 240.0, 0),
        ('Clio', 'Renault', 'Hatchback', 180.0, 0),
        ('Coral', 'Yugo', 'Hatchback', 20.0, 0),
    ]

    c.executemany('''
        INSERT INTO cars (model, brand, category, daily_rate, is_rented)
        VALUES (?, ?, ?, ?, ?)
    ''', cars)

    conn.commit()
    print("Inserted initial cars into the database.")
else:
    print("Cars already exist in the database, skipping insertion.")

conn.close()

print("Database and tables created successfully.")

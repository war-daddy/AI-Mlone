import csv
import sqlite3
import os

def setup_users_database(db_filename='users_data.db'):
    conn = sqlite3.connect(db_filename)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    ''')
    conn.commit()
    return conn

def import_csv_to_db(csv_filename, conn):
    if not os.path.exists(csv_filename):
        print(f"Error: The file {csv_filename} does not exist.")
        return

    cursor = conn.cursor()
    try:
        with open(csv_filename, mode='r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            count = 0
            for row in csv_reader:
                try:
                    cursor.execute('''
                        INSERT INTO users (name, email)
                        VALUES (?, ?)
                    ''', (row['name'], row['email']))
                    count += 1
                except sqlite3.IntegrityError:
                    print(f"Skipping duplicate email: {row['email']}")
            conn.commit()
            print(f"Successfully imported {count} records from {csv_filename}.")
    except Exception as e:
        print(f"Failed to read CSV or insert into DB: {e}")

def display_users(conn):
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users')
    rows = cursor.fetchall()
    print("--- Users in SQLite Database ---")
    for row in rows:
        print(f"ID: {row[0]} | Name: {row[1]} | Email: {row[2]}")

if __name__ == "__main__":
    csv_file = 'users.csv'
    db_file = 'users_data.db'
    
    print("Setting up database...")
    connection = setup_users_database(db_file)
    
    print(f"Importing {csv_file} to database...")
    import_csv_to_db(csv_file, connection)
    
    display_users(connection)
    connection.close()

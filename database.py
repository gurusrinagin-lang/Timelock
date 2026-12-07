
import sqlite3
from datetime import date


DB_NAME = "timelock.db"


# Connect to the database
def connect_db():
    return sqlite3.connect(DB_NAME)


# Create the application usage table
def create_table():
    with connect_db() as connection:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS app_usage (
                app_name TEXT,
                usage_date TEXT,
                usage_seconds REAL,
                PRIMARY KEY (app_name, usage_date)
            )
        """)


# Save application usage
def save_usage(app_name, seconds):

    if not app_name or seconds <= 0:
        return

    today = date.today().isoformat()

    with connect_db() as connection:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO app_usage (
                app_name,
                usage_date,
                usage_seconds
            )
            VALUES (?, ?, ?)

            ON CONFLICT(app_name, usage_date)
            DO UPDATE SET
                usage_seconds = usage_seconds + excluded.usage_seconds
        """, (app_name, today, seconds))


# Retrieve today's application usage
def get_usage():

    today = date.today().isoformat()

    with connect_db() as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT app_name, usage_seconds
            FROM app_usage
            WHERE usage_date = ?
        """, (today,))

        records = cursor.fetchall()

    return records


# Main execution
if __name__ == "__main__":

    create_table()

    print("TimeLock database created successfully!")

"""
SQLite database migration utility for dental clinic system
This script adds any missing columns to the appointment table
"""

import sqlite3
import os
import sys

def main():
    # Get the database file path
    db_path = os.path.join(os.path.dirname(__file__), 'dental_clinic.db')
    
    if not os.path.exists(db_path):
        print(f"Error: Database file not found at {db_path}")
        sys.exit(1)
    
    print(f"Found database at {db_path}")
    
    # Connect to the database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check existing schema
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [table[0] for table in cursor.fetchall()]
        print(f"Found tables: {', '.join(tables)}")
        
        if 'appointment' not in tables:
            print("Error: appointment table does not exist!")
            sys.exit(1)
        
        # Check if columns exist in appointment table
        cursor.execute("PRAGMA table_info(appointment)")
        columns = cursor.fetchall()
        column_names = [column[1] for column in columns]
        print(f"Existing columns in appointment table: {', '.join(column_names)}")
        
        # Add missing columns if they don't exist
        changes_made = False
        
        if 'completed_by' not in column_names:
            print("Adding 'completed_by' column to appointment table...")
            cursor.execute("ALTER TABLE appointment ADD COLUMN completed_by INTEGER")
            changes_made = True
        
        if 'completed_at' not in column_names:
            print("Adding 'completed_at' column to appointment table...")
            cursor.execute("ALTER TABLE appointment ADD COLUMN completed_at TIMESTAMP")
            changes_made = True
        
        # Commit changes
        if changes_made:
            conn.commit()
            print("Database schema updated successfully!")
        else:
            print("No changes were needed. Schema is up to date.")
        
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()
        sys.exit(1)
    finally:
        conn.close()
    
    print("Migration completed")

if __name__ == "__main__":
    main()

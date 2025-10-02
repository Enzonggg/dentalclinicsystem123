import sqlite3
import os
from datetime import datetime

def migrate_database():
    """
    Add missing columns needed for appointment completion tracking
    """
    print("Starting database migration...")
    
    db_path = os.path.join(os.path.dirname(__file__), 'dental_clinic.db')
    
    if not os.path.exists(db_path):
        print(f"Database file not found at: {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if the completed_at column exists in the appointment table
    cursor.execute("PRAGMA table_info(appointment)")
    columns = cursor.fetchall()
    column_names = [column[1] for column in columns]
    
    if 'completed_by' not in column_names:
        print("Adding completed_by column to appointment table")
        cursor.execute("ALTER TABLE appointment ADD COLUMN completed_by INTEGER")
    
    if 'completed_at' not in column_names:
        print("Adding completed_at column to appointment table")
        cursor.execute("ALTER TABLE appointment ADD COLUMN completed_at TIMESTAMP")
    
    # Update completed appointments that don't have completed_at set
    cursor.execute("""
        UPDATE appointment 
        SET completed_at = datetime('now'), completed_by = doctor_id 
        WHERE status = 'completed' AND completed_at IS NULL
    """)
    
    updated_rows = cursor.rowcount
    print(f"Updated {updated_rows} completed appointments with missing timestamps")
    
    conn.commit()
    conn.close()
    
    print("Database migration completed successfully")

if __name__ == "__main__":
    migrate_database()

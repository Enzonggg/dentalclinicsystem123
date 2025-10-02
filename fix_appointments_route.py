import os
import sqlite3
from datetime import datetime

def fix_appointment_table():
    """
    Fix appointment table by adding missing columns and correcting any data issues
    """
    print("Starting appointment table fix...")
    
    # Get the database file path
    db_path = os.path.join(os.path.dirname(__file__), 'dental_clinic.db')
    
    if not os.path.exists(db_path):
        print(f"Error: Database file not found at {db_path}")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check the current structure of the appointment table
        cursor.execute("PRAGMA table_info(appointment)")
        columns = [column[1] for column in cursor.fetchall()]
        print(f"Current appointment table columns: {columns}")
        
        # Add the missing columns if they don't exist
        if 'completed_by' not in columns:
            print("Adding completed_by column to appointment table")
            cursor.execute("ALTER TABLE appointment ADD COLUMN completed_by INTEGER")
            print("Successfully added completed_by column")
        
        if 'completed_at' not in columns:
            print("Adding completed_at column to appointment table")
            cursor.execute("ALTER TABLE appointment ADD COLUMN completed_at TIMESTAMP")
            print("Successfully added completed_at column")
        
        # Update completed appointments to have the completed info
        cursor.execute("""
        UPDATE appointment 
        SET completed_by = doctor_id, 
            completed_at = datetime('now')
        WHERE status = 'completed' AND completed_by IS NULL
        """)
        updated_count = cursor.rowcount
        print(f"Updated {updated_count} completed appointments with missing data")
        
        # Commit the changes
        conn.commit()
        print("Appointment table fixes applied successfully")
        return True
        
    except Exception as e:
        print(f"Error fixing appointment table: {str(e)}")
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    fix_appointment_table()
    print("Script completed.")

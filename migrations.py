import sqlite3
import os

def run_migrations():
    """Add missing columns to appointment table"""
    print("Running database migrations...")
    
    db_path = os.path.join(os.path.dirname(__file__), 'dental_clinic.db')
    
    if not os.path.exists(db_path):
        print(f"Database file not found at {db_path}")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if columns exist
        cursor.execute("PRAGMA table_info(appointment)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # Add missing columns if they don't exist
        if 'completed_by' not in columns:
            print("Adding completed_by column to appointment table")
            cursor.execute("ALTER TABLE appointment ADD COLUMN completed_by INTEGER")
        
        if 'completed_at' not in columns:
            print("Adding completed_at column to appointment table")
            cursor.execute("ALTER TABLE appointment ADD COLUMN completed_at TIMESTAMP")
        
        # Update any completed appointments to have a completed_at value
        cursor.execute("""
            UPDATE appointment 
            SET completed_at = date, completed_by = doctor_id 
            WHERE status = 'completed' AND completed_at IS NULL
        """)
        
        conn.commit()
        print("Database migration completed successfully")
        return True
        
    except Exception as e:
        print(f"Migration error: {str(e)}")
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    run_migrations()

import os
import sqlite3
import sys

def add_missing_columns():
    """Add missing columns to database tables if they don't exist"""
    
    db_path = os.path.join(os.path.dirname(__file__), 'dental_clinic.db')
    
    if not os.path.exists(db_path):
        print(f"Database file not found at {db_path}")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if columns exist in appointment table
        cursor.execute("PRAGMA table_info(appointment)")
        appointment_columns = [column[1] for column in cursor.fetchall()]
        
        # Add missing columns if they don't exist
        if 'completed_by' not in appointment_columns:
            try:
                print("Adding completed_by column to appointment table")
                cursor.execute("ALTER TABLE appointment ADD COLUMN completed_by INTEGER")
                print("Successfully added completed_by column")
            except sqlite3.OperationalError as e:
                print(f"Error adding completed_by column: {str(e)}")
        
        if 'completed_at' not in appointment_columns:
            try:
                print("Adding completed_at column to appointment table")
                cursor.execute("ALTER TABLE appointment ADD COLUMN completed_at TIMESTAMP")
                print("Successfully added completed_at column")
            except sqlite3.OperationalError as e:
                print(f"Error adding completed_at column: {str(e)}")
        
        # Check if columns exist in notification table
        cursor.execute("PRAGMA table_info(notification)")
        notification_columns = [column[1] for column in cursor.fetchall()]
        
        # Add missing columns if they don't exist
        if 'is_read' not in notification_columns:
            try:
                print("Adding is_read column to notification table")
                cursor.execute("ALTER TABLE notification ADD COLUMN is_read INTEGER DEFAULT 0")
                print("Successfully added is_read column")
            except sqlite3.OperationalError as e:
                print(f"Error adding is_read column: {str(e)}")
        
        # Make sure to commit changes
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
    print("Running database migration to add missing columns...")
    success = add_missing_columns()
    if success:
        print("Migration completed successfully!")
        sys.exit(0)
    else:
        print("Migration failed!")
        sys.exit(1)

import os
import sqlite3

def fix_profile_picture_column():
    """
    Fix the profile_picture column in the user table
    This script should be run once to ensure the column exists
    """
    print("Starting database fix for user.profile_picture...")
    
    # Define possible database locations
    possible_locations = [
        'dental_clinic.db',  # Current directory
        'instance/dental_clinic.db',  # Flask default location
        os.path.join(os.path.dirname(__file__), 'dental_clinic.db')  # Absolute path
    ]
    
    db_path = None
    
    # Check if database exists in any of the possible locations
    for location in possible_locations:
        if os.path.exists(location):
            db_path = location
            print(f"Found existing database at: {db_path}")
            break
    
    if not db_path:
        print("Database file not found. Please run initialize_database.py first to create the database.")
        print("Command: python initialize_database.py")
        return False
    
    # Connect to SQLite database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if profile_picture column exists
        cursor.execute("PRAGMA table_info(user)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # Add the column if it doesn't exist
        if 'profile_picture' not in columns:
            print("Adding profile_picture column to user table...")
            cursor.execute("ALTER TABLE user ADD COLUMN profile_picture VARCHAR(200)")
            conn.commit()
            print("Profile picture column added successfully")
            return True
        else:
            print("profile_picture column already exists in user table")
            return True
            
    except Exception as e:
        print(f"Error: {str(e)}")
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    success = fix_profile_picture_column()
    if success:
        print("Database update complete!")
    else:
        print("Database update failed! Try running initialize_database.py first.")
        print("Command: python initialize_database.py")

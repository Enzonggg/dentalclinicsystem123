"""
Database initialization script for Dental Clinic System
This script creates the database file if it doesn't exist and ensures all required tables and columns are present
"""

import os
import sys
import sqlite3
from datetime import datetime

def initialize_database():
    """Create or update the database with all required tables and columns"""
    print("Initializing database...")
    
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
    
    # If database doesn't exist, create it in the current directory
    if db_path is None:
        db_path = os.path.join(os.path.dirname(__file__), 'dental_clinic.db')
        print(f"Database not found. Creating new database at: {db_path}")
        
        # Create the database with required tables
        create_tables(db_path)
        return
    
    # Database exists, ensure all required columns are present
    add_missing_columns(db_path)

def create_tables(db_path):
    """Create all necessary tables in the database"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create user table with profile_picture column
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            role TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            date_of_birth DATE,
            created_at TIMESTAMP,
            profile_picture TEXT
        )
        ''')
        
        # Create appointment table with all needed columns
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS appointment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            date TIMESTAMP NOT NULL,
            reason TEXT NOT NULL,
            status TEXT DEFAULT 'scheduled',
            notes TEXT,
            created_at TIMESTAMP,
            completed_by INTEGER,
            completed_at TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES user (id),
            FOREIGN KEY (doctor_id) REFERENCES user (id)
        )
        ''')
        
        # Create medical_record table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS medical_record (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_id INTEGER,
            diagnosis TEXT NOT NULL,
            treatment TEXT NOT NULL,
            prescription TEXT,
            notes TEXT,
            date TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES user (id),
            FOREIGN KEY (doctor_id) REFERENCES user (id),
            FOREIGN KEY (appointment_id) REFERENCES appointment (id)
        )
        ''')
        
        # Create notification table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS notification (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            is_read BOOLEAN DEFAULT 0,
            created_at TIMESTAMP,
            title TEXT,
            notification_type TEXT DEFAULT 'info',
            FOREIGN KEY (user_id) REFERENCES user (id)
        )
        ''')
        
        conn.commit()
        print("Tables created successfully.")
        
        # Create admin user if not exists
        create_admin_user(cursor, conn)
        
        conn.close()
        return True
    except Exception as e:
        print(f"Error creating tables: {str(e)}")
        return False

def create_admin_user(cursor, conn):
    """Create default admin user if no admin exists"""
    try:
        cursor.execute("SELECT COUNT(*) FROM user WHERE role = 'admin'")
        admin_count = cursor.fetchone()[0]
        
        if admin_count == 0:
            # Use hardcoded password hash for 'admin123'
            password_hash = 'pbkdf2:sha256:150000$HVEPJmZF$56ecb2e8456e8e910a8422f78ebc1524c5e8e08cf51dc8abe1c3a7d82ccb4bec'
            
            cursor.execute('''
            INSERT INTO user (username, password, email, first_name, last_name, role, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', ('admin', password_hash, 'admin@example.com', 'Admin', 'User', 'admin', datetime.now()))
            
            conn.commit()
            print("Admin user created successfully. Username: admin, Password: admin123")
    except Exception as e:
        print(f"Error creating admin user: {str(e)}")

def add_missing_columns(db_path):
    """Add missing columns to existing tables"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if user table has profile_picture column
        cursor.execute("PRAGMA table_info(user)")
        user_columns = [column[1] for column in cursor.fetchall()]
        
        if 'profile_picture' not in user_columns:
            print("Adding profile_picture column to user table...")
            cursor.execute("ALTER TABLE user ADD COLUMN profile_picture TEXT")
            print("Successfully added profile_picture column")
        else:
            print("profile_picture column already exists in user table")
        
        # Check if appointment table has necessary columns
        cursor.execute("PRAGMA table_info(appointment)")
        appointment_columns = [column[1] for column in cursor.fetchall()]
        
        if 'completed_by' not in appointment_columns:
            print("Adding completed_by column to appointment table...")
            cursor.execute("ALTER TABLE appointment ADD COLUMN completed_by INTEGER")
            print("Successfully added completed_by column")
        
        if 'completed_at' not in appointment_columns:
            print("Adding completed_at column to appointment table...")
            cursor.execute("ALTER TABLE appointment ADD COLUMN completed_at TIMESTAMP")
            print("Successfully added completed_at column")
        
        # Check if notification table has necessary columns
        cursor.execute("PRAGMA table_info(notification)")
        notification_columns = [column[1] for column in cursor.fetchall()]
        
        if 'is_read' not in notification_columns:
            print("Adding is_read column to notification table...")
            cursor.execute("ALTER TABLE notification ADD COLUMN is_read BOOLEAN DEFAULT 0")
            print("Successfully added is_read column")
        
        if 'title' not in notification_columns:
            print("Adding title column to notification table...")
            cursor.execute("ALTER TABLE notification ADD COLUMN title TEXT")
            print("Successfully added title column")
            
        if 'notification_type' not in notification_columns:
            print("Adding notification_type column to notification table...")
            cursor.execute("ALTER TABLE notification ADD COLUMN notification_type TEXT DEFAULT 'info'")
            print("Successfully added notification_type column")
        
        conn.commit()
        print("Database columns updated successfully")
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding missing columns: {str(e)}")
        return False

if __name__ == "__main__":
    initialize_database()
    print("Database initialization completed!")

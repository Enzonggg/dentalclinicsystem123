import os
from app import db, User, app

def check_database():
    with app.app_context():
        # Check if database file exists
        db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'dental_clinic.db')
        if os.path.exists(db_path):
            print(f"Database file exists at: {db_path}")
            # File size check
            print(f"Database file size: {os.path.getsize(db_path)} bytes")
        else:
            print(f"Database file DOES NOT exist at: {db_path}")
        
        # Check engine connection
        try:
            connection = db.engine.connect()
            print("Successfully connected to database")
            connection.close()
        except Exception as e:
            print(f"Failed to connect to database: {str(e)}")
        
        # Check table existence
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        print(f"Tables in database: {tables}")
        
        # Check if user table has records
        try:
            user_count = User.query.count()
            print(f"User count: {user_count}")
            if user_count > 0:
                admin = User.query.filter_by(role='admin').first()
                if admin:
                    print(f"Admin user exists: {admin.username}, {admin.email}")
        except Exception as e:
            print(f"Error querying User table: {str(e)}")

if __name__ == "__main__":
    check_database()

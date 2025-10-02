from app import app, add_missing_columns, db, User
from werkzeug.security import generate_password_hash
from datetime import datetime
import os

def initialize_database():
    """Initialize the database by creating all tables and an admin user if needed"""
    print("Initializing database...")
    
    try:
        # Create all tables
        with app.app_context():
            db.create_all()
            print("Tables created successfully")
            
            # Check if admin user exists, create if not
            admin = User.query.filter_by(role='admin').first()
            if not admin:
                admin = User(
                    username='admin',
                    password=generate_password_hash('admin123'),
                    email='admin@example.com',
                    role='admin',
                    first_name='Admin',
                    last_name='User',
                    created_at=datetime.utcnow()
                )
                db.session.add(admin)
                db.session.commit()
                print("Admin user created - Username: admin, Password: admin123")
            else:
                print("Admin user already exists")
                
        return True
    except Exception as e:
        print(f"Error initializing database: {str(e)}")
        return False

if __name__ == "__main__":
    # First, initialize the database (create tables)
    if not initialize_database():
        print("WARNING: Database initialization failed. The application may not work correctly.")
    
    # Then ensure any missing columns are added
    add_missing_columns()
    
    # Start the Flask app
    app.run(
        host='127.0.0.1',  # Local host address
        port=5000,         # Default Flask port
        debug=True         # Enable debug mode for development
    )
    
    # Alternatively, for production deployment, use:
    # app.run(host='0.0.0.0', port=5000, debug=False)

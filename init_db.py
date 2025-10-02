from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
from datetime import datetime
import os
import sys

# Create a minimal Flask app just for DB initialization
app = Flask(__name__)
app.config['SECRET_KEY'] = 'dental_clinic_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dental_clinic.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Define models (simplified versions of your models)
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    role = db.Column(db.String(20), nullable=False)
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    date_of_birth = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Appointment(db.Model):
    __tablename__ = 'appointment'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    date = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=True)
    reason = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='scheduled')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_by = db.Column(db.Integer, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)

class MedicalRecord(db.Model):
    __tablename__ = 'medical_record'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), nullable=True)
    diagnosis = db.Column(db.Text, nullable=False)
    treatment = db.Column(db.Text, nullable=False)
    prescription = db.Column(db.Text)
    notes = db.Column(db.Text)
    date = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    __tablename__ = 'notification'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)
    title = db.Column(db.String(100), nullable=True)
    notification_type = db.Column(db.String(20), default='info')

# Main initialization code
def init_db():
    print("Starting database initialization...")
    db_path = os.path.join(os.path.dirname(__file__), "dental_clinic.db")
    
    # Check if database already exists
    if os.path.exists(db_path):
        print(f"Warning: Database already exists at {db_path}")
        choice = input("Do you want to reset the database? (y/N): ").lower()
        if choice == 'y':
            try:
                os.remove(db_path)
                print(f"Removed existing database file")
            except Exception as e:
                print(f"Error removing database: {str(e)}")
                return False
        else:
            print("Aborting operation")
            return False
    
    # Create all tables
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        print("Created database tables successfully")
        
        # Create admin user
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
        try:
            db.session.commit()
            print("Created admin user: username=admin, password=admin123")
        except Exception as e:
            db.session.rollback()
            print(f"Error creating admin: {str(e)}")
            return False
    
    print("Database initialization complete!")
    return True

if __name__ == '__main__':
    if init_db():
        print("Database setup successful. You can now start the application.")
        sys.exit(0)
    else:
        print("Database setup failed.")
        sys.exit(1)

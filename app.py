import utils.http_session
import utils.transport
import utils.session
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename  # Add this import for secure_filename
from functools import wraps
from datetime import datetime, timedelta
import random
import os
from sqlalchemy import text  # Add this import for raw SQL queries
from date_utils import parse_date_safely  # Import the new utility function

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dental_clinic.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Import the API blueprint
from app_api import api

# Register the API blueprint
app.register_blueprint(api)

# Define models
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    date_of_birth = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.now)
    profile_picture = db.Column(db.String(200))  # Add this line for profile picture
    
    # Relationships - properly defined with explicit foreign keys
    medical_records = db.relationship('MedicalRecord', 
                                    foreign_keys='MedicalRecord.patient_id',
                                    backref='patient')
    created_medical_records = db.relationship('MedicalRecord', 
                                           foreign_keys='MedicalRecord.doctor_id',
                                           backref='doctor')
    appointments_as_patient = db.relationship('Appointment', 
                                           foreign_keys='Appointment.patient_id', 
                                           backref='patient')
    appointments_as_doctor = db.relationship('Appointment', 
                                          foreign_keys='Appointment.doctor_id', 
                                          backref='doctor')

class Appointment(db.Model):
    __tablename__ = 'appointment'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    date = db.Column(db.DateTime, nullable=False)
    reason = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='scheduled')  # scheduled, completed, cancelled
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    completed_by = db.Column(db.Integer, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # Relationship to medical records
    medical_records = db.relationship('MedicalRecord', backref='appointment', lazy='dynamic')
    # No need to redefine patient/doctor relationships - they're handled in the User model

class MedicalRecord(db.Model):
    __tablename__ = 'medical_record'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), nullable=True)
    diagnosis = db.Column(db.String(255), nullable=False)
    treatment = db.Column(db.Text, nullable=False)
    prescription = db.Column(db.Text)
    notes = db.Column(db.Text)
    date = db.Column(db.DateTime, default=datetime.now)
    
    # No need to redefine relationships - they're handled in the User and Appointment models

class Notification(db.Model):
    __tablename__ = 'notification'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # Relationship
    user = db.relationship('User', backref=db.backref('notifications', lazy=True))

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Role required decorator
def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'role' not in session or session['role'] not in roles:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def add_missing_columns():
    """Add missing columns to database tables if they don't exist"""
    import sqlite3
    import os
    
    db_path = os.path.join(os.path.dirname(__file__), 'dental_clinic.db')
    
    if not os.path.exists(db_path):
        print(f"Database file not found at {db_path}")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if profile_picture column exists in user table - PRIORITIZE THIS CHECK
        cursor.execute("PRAGMA table_info(user)")
        user_columns = [column[1] for column in cursor.fetchall()]
        
        # Add profile_picture column if it doesn't exist - THIS IS THE CRITICAL FIX
        if 'profile_picture' not in user_columns:
            try:
                print("Adding profile_picture column to user table")
                cursor.execute("ALTER TABLE user ADD COLUMN profile_picture VARCHAR(200)")
                print("Successfully added profile_picture column")
            except sqlite3.OperationalError as e:
                print(f"Error adding profile_picture column: {str(e)}")
        else:
            print("profile_picture column already exists in user table")
        
        # Continue with other column checks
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
        
        # Check if profile_picture column exists in user table
        cursor.execute("PRAGMA table_info(user)")
        user_columns = [column[1] for column in cursor.fetchall()]
        
        # Add profile_picture column if it doesn't exist
        if 'profile_picture' not in user_columns:
            try:
                print("Adding profile_picture column to user table")
                cursor.execute("ALTER TABLE user ADD COLUMN profile_picture VARCHAR(200)")
                print("Successfully added profile_picture column")
            except sqlite3.OperationalError as e:
                print(f"Error adding profile_picture column: {str(e)}")
        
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

# Add this line to ensure the function is called at application startup
print("Checking for missing database columns...")
add_missing_columns()

# Initialize the app
def init_app():
    try:
        with app.app_context():
            print("Checking database tables...")
            inspector = db.inspect(db.engine)
            existing_tables = inspector.get_table_names()
            
            if not existing_tables:
                print("No existing tables found. Creating tables...")
                db.create_all()
                print("Tables created successfully")
                
                # Check if admin user exists
                admin = User.query.filter_by(role='admin').first()
                if not admin:
                    try:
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
                        print("Admin user created with username: admin, password: admin123")
                    except Exception as e:
                        db.session.rollback()
                        print(f"Error creating admin: {str(e)}")
            else:
                print(f"Found existing tables: {', '.join(existing_tables)}")
    except Exception as e:
        print(f"Error in init_app: {str(e)}")

# API endpoints for AJAX requests
@app.route('/api/check-username', methods=['POST'])
def check_username():
    username = request.json.get('username')
    user = User.query.filter_by(username=username).first()
    return jsonify({'exists': user is not None})

@app.route('/api/check-email', methods=['POST'])
def check_email():
    email = request.json.get('email')
    user = User.query.filter_by(email=email).first()
    return jsonify({'exists': user is not None})

@app.route('/api/notifications')
@login_required
def get_notifications():
    user_id = session['user_id']
    notifications = Notification.query.filter_by(user_id=user_id, read=False).order_by(Notification.created_at.desc()).all()
    result = []
    for notification in notifications:
        result.append({
            'id': notification.id,
            'title': notification.title,
            'message': notification.message,
            'created_at': notification.created_at.strftime('%Y-%m-%d %H:%M'),
            'type': notification.notification_type
        })
    return jsonify(result)

@app.route('/api/notifications/mark-read', methods=['POST'])
@login_required
def mark_notification_read():
    notification_id = request.json.get('notification_id')
    notification = Notification.query.get(notification_id)
    
    if not notification or notification.user_id != session['user_id']:
        return jsonify({'success': False, 'message': 'Notification not found'}), 404
    
    notification.read = True
    db.session.commit()
    return jsonify({'success': True})

# Helper function to create notifications
def create_notification(user_id, title, message, notification_type='info'):
    try:
        # Check if all required fields are provided
        if not user_id or not message:
            app.logger.error(f"Missing required fields for notification: user_id={user_id}, message={message}")
            return None
            
        # Check if the notification model has the expected columns
        notification = Notification(
            user_id=user_id,
            message=message
        )
        
        # Add optional fields if they exist in the model
        if hasattr(Notification, 'title'):
            notification.title = title
            
        if hasattr(Notification, 'notification_type'):
            notification.notification_type = notification_type
            
        db.session.add(notification)
        db.session.commit()
        return notification
    except Exception as e:
        app.logger.error(f"Error creating notification: {str(e)}")
        db.session.rollback()
        return None

# API endpoint for appointment status updates
@app.route('/api/appointments/<int:appointment_id>/status', methods=['POST', 'PUT'])
@login_required
def update_appointment_status(appointment_id):
    try:
        data = request.get_json()
        status = data.get('status')
        
        if not status:
            return jsonify({'success': False, 'message': 'No status provided'}), 400
        
        # Use raw SQL to avoid ORM issues with missing columns
        stmt = text("""
        SELECT id, patient_id, doctor_id 
        FROM appointment 
        WHERE id = :appointment_id
        """)
        
        result = db.session.execute(stmt, {"appointment_id": appointment_id}).fetchone()
        
        if not result:
            return jsonify({'success': False, 'message': 'Appointment not found'}), 404
        
        # Check permissions
        user_id = session.get('user_id')
        user_role = session.get('role')
        
        appointment_data = {
            'id': result[0],
            'patient_id': result[1],
            'doctor_id': result[2]
        }
        
        if user_role == 'patient' and appointment_data['patient_id'] != user_id:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403
            
        if user_role == 'doctor' and appointment_data['doctor_id'] != user_id:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403
        
        # Update using simple SQL that doesn't depend on problematic columns
        update_stmt = text("""
        UPDATE appointment
        SET status = :status
        WHERE id = :appointment_id
        """)
        
        db.session.execute(update_stmt, {
            "status": status,
            "appointment_id": appointment_id
        })
        
        db.session.commit()
        
        # Create a simple notification
        try:
            # Get appointment date for notification
            date_stmt = text("""
            SELECT date FROM appointment WHERE id = :appointment_id
            """)
            date_result = db.session.execute(date_stmt, {"appointment_id": appointment_id}).fetchone()
            appt_date = date_result[0] if date_result else "scheduled date"
            
            notification_message = f"Your appointment on {appt_date} has been marked as {status}."
            
            if appointment_data['patient_id']:
                # Simple notification insertion
                notify_stmt = text("""
                INSERT INTO notification (user_id, message, created_at)
                VALUES (:user_id, :message, :created_at)
                """)
                
                db.session.execute(notify_stmt, {
                    "user_id": appointment_data['patient_id'],
                    "message": notification_message,
                    "created_at": datetime.now()
                })
                
                db.session.commit()
        except Exception as e:
            # Log but don't fail if notification creation fails
            app.logger.error(f"Error creating notification: {str(e)}")
            
        return jsonify({
            'success': True, 
            'message': 'Appointment status updated successfully to ' + status
        })
            
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error updating appointment status: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

# Helper function to safely parse date strings with various formats
def safe_parse_date(date_string):
    # If already a datetime object, return it directly
    if isinstance(date_string, datetime):
        return date_string
        
    # If not a string (could be None or something else), return current datetime
    if not isinstance(date_string, str):
        return datetime.now()
        
    # Try different formats
    formats = [
        '%Y-%m-%d %H:%M:%S.%f',  # Format with microseconds
        '%Y-%m-%d %H:%M:%S',     # Format without microseconds
        '%Y-%m-%d %H:%M',        # Format without seconds
        '%Y-%m-%d'               # Just date
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue
            
    # If all formats fail, return current time instead of string
    app.logger.warning(f"Could not parse date string: {date_string}, using current time instead")
    return datetime.now()

# Modify the patient_dashboard route to use a defensive query approach
@app.route('/patient/dashboard')
@login_required
@role_required(['patient'])
def patient_dashboard():
    try:
        user_id = session['user_id']
        patient = User.query.get(user_id)
        
        # Use a simple query that doesn't rely on completed_by/completed_at
        appointments = db.session.query(
            Appointment.id, 
            Appointment.patient_id, 
            Appointment.doctor_id,
            Appointment.date,
            Appointment.reason,
            Appointment.status,
            Appointment.notes,
            Appointment.created_at
        ).filter(
            Appointment.patient_id == user_id
        ).order_by(Appointment.date.desc()).all()
        
        return render_template('patient/dashboard.html', 
                              patient=patient, 
                              appointments=appointments)
                              
    except Exception as e:
        app.logger.error(f"Error in patient_dashboard: {str(e)}")
        flash('An error occurred. Please try again.', 'danger')
        return render_template('error.html', error=str(e))

@app.route('/patient/appointments')
@login_required
@role_required(['patient'])
def patient_appointments():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if session.get('role') != 'patient':
        flash('Access denied. Patient privileges required.', 'danger')
        return redirect(url_for('dashboard'))
    
    patient_id = session['user_id']
    
    # Fetch appointments for the patient
    appointments = Appointment.query.filter_by(patient_id=patient_id).all()
    
    # Fetch all doctors for the appointment booking form
    doctors = User.query.filter_by(role='doctor').all()
    
    return render_template('patient/appointments.html', 
                          appointments=appointments,
                          doctors=doctors)

@app.route('/patient/profile')
@login_required
@role_required(['patient'])
def patient_profile():
    try:
        user_id = session['user_id']
        patient = User.query.get(user_id)
        
        # Get recent appointments directly (don't use relationship)
        appointments = db.session.query(
            Appointment.id, 
            Appointment.patient_id, 
            Appointment.doctor_id,
            Appointment.date,
            Appointment.reason,
            Appointment.status,
            Appointment.notes,
            Appointment.created_at
        ).filter(
            Appointment.patient_id == user_id
        ).order_by(Appointment.date.desc()).limit(3).all()
        
        return render_template('patient/profile.html', 
                              patient=patient, 
                              appointments=appointments)
                              
    except Exception as e:
        app.logger.error(f"Error in patient_profile: {str(e)}")
        flash('An error occurred. Please try again.', 'danger')
        return render_template('error.html', error=str(e))

@app.route('/patient/update_profile', methods=['POST'])
@login_required
@role_required(['patient'])
def patient_update_profile():
    user_id = session['user_id']
    patient = User.query.get(user_id)
    
    patient.first_name = request.form.get('first_name')
    patient.last_name = request.form.get('last_name')
    patient.email = request.form.get('email')
    patient.phone = request.form.get('phone')
    
    date_of_birth = request.form.get('date_of_birth')
    if date_of_birth:
        patient.date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d')
    
    patient.address = request.form.get('address')
    
    db.session.commit()
    flash('Profile updated successfully', 'success')
    return redirect(url_for('patient_profile'))

@app.route('/patient/change_password', methods=['POST'])
@login_required
def change_password():
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if not check_password_hash(user.password, current_password):
        flash('Current password is incorrect', 'error')
        return redirect(url_for('patient_profile'))
    
    if new_password != confirm_password:
        flash('New passwords do not match', 'error')
        return redirect(url_for('patient_profile'))
    
    user.password = generate_password_hash(new_password)
    db.session.commit()
    
    flash('Password changed successfully', 'success')
    return redirect(url_for('patient_profile'))

@app.route('/patient/book_appointment', methods=['POST'])
@login_required
@role_required(['patient'])
def book_appointment():
    try:
        date_str = request.form.get('date')
        reason = request.form.get('reason')
        doctor_id = request.form.get('doctor_id')
        
        # Convert date string to datetime object
        date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
        
        # Use raw SQL to avoid ORM issues with missing columns
        stmt = text("""
        INSERT INTO appointment (patient_id, doctor_id, date, reason, status, notes, created_at)
        VALUES (:patient_id, :doctor_id, :date, :reason, :status, :notes, :created_at)
        """)
        
        db.session.execute(stmt, {
            "patient_id": session['user_id'],
            "doctor_id": doctor_id,
            "date": date,
            "reason": reason,
            "status": "scheduled",
            "notes": None,
            "created_at": datetime.now()
        })
        
        db.session.commit()
        
        flash('Appointment scheduled successfully', 'success')
        return redirect(url_for('patient_appointments'))
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error in book_appointment: {str(e)}")
        flash(f'An error occurred: {str(e)}', 'error')
        return redirect(url_for('patient_appointments'))

@app.route('/patient/cancel_appointment/<int:appointment_id>', methods=['POST'])
@login_required
@role_required(['patient'])
def patient_cancel_appointment(appointment_id):
    try:
        # Get appointment with raw SQL to avoid ORM issues
        stmt = text("""
        SELECT id, patient_id, doctor_id, date
        FROM appointment
        WHERE id = :appointment_id
        """)
        
        result = db.session.execute(stmt, {"appointment_id": appointment_id}).fetchone()
        
        if not result or result[1] != session['user_id']:
            flash('Appointment not found or not authorized', 'error')
            return redirect(url_for('patient_appointments'))
        
        # Extract data
        appointment_data = {
            'id': result[0],
            'patient_id': result[1],
            'doctor_id': result[2],
            'date': safe_parse_date(result[3])
        }
        
        # Update status with raw SQL
        update_stmt = text("""
        UPDATE appointment
        SET status = 'cancelled'
        WHERE id = :appointment_id
        """)
        
        db.session.execute(update_stmt, {"appointment_id": appointment_id})
        db.session.commit()
        
        # Get patient info for notification
        patient = User.query.get(session['user_id'])
        
        # Notify doctor if assigned
        if appointment_data['doctor_id']:
            create_notification(
                appointment_data['doctor_id'],
                'Appointment Cancelled',
                f'Patient {patient.first_name} {patient.last_name} cancelled their appointment scheduled for {appointment_data["date"].strftime("%Y-%m-%d %H:%M")}.',
                'warning'
            )
        
        flash('Appointment cancelled successfully', 'success')
        return redirect(url_for('patient_appointments'))
    except Exception as e:
        app.logger.error(f"Error in patient_cancel_appointment: {str(e)}")
        db.session.rollback()
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for('patient_appointments'))

# Receptionist routes
@app.route('/receptionist/dashboard')
@login_required
@role_required(['receptionist'])
def receptionist_dashboard():
    try:
        today = datetime.now().date()
        
        # Use explicit SQL query with only the columns we know exist
        stmt = text("""
        SELECT id, patient_id, doctor_id, date, reason, status, notes, created_at
        FROM appointment 
        WHERE date(date) = :today
        ORDER BY date
        """)
        
        results = db.session.execute(stmt, {"today": today}).fetchall()
        
        # Create simple dictionary objects for the template
        today_appointments = []
        for row in results:
            appt = {
                'id': row[0],
                'date': safe_parse_date(row[3]),  # Use safe parsing function
                'reason': row[4],
                'status': row[5],
                'notes': row[6],
                'created_at': row[7]
            }
            
            # Separately query the patient and doctor info
            if row[1]:  # patient_id
                patient = User.query.get(row[1])
                appt['patient'] = {
                    'id': patient.id,
                    'first_name': patient.first_name,
                    'last_name': patient.last_name
                }
            
            if row[2]:  # doctor_id
                doctor = User.query.get(row[2])
                appt['doctor'] = {
                    'id': doctor.id,
                    'first_name': doctor.first_name,
                    'last_name': doctor.last_name
                }
                
            today_appointments.append(appt)
        
        # Simple count queries
        patients_count = User.query.filter_by(role='patient').count()
        completed_today_count = db.session.execute(
            text("SELECT COUNT(*) FROM appointment WHERE status = 'completed' AND date(date) = date('now')")
        ).scalar()
        appointments_count = db.session.execute(
            text("SELECT COUNT(*) FROM appointment")
        ).scalar()
        
        return render_template('receptionist/dashboard.html',
                             today_appointments=today_appointments,
                             patients_count=patients_count,
                             appointments_count=appointments_count,
                             completed_today_count=completed_today_count)
                             
    except Exception as e:
        app.logger.error(f"Error in receptionist_dashboard: {str(e)}")
        flash('An error occurred. Please try again.', 'danger')
        return render_template('error.html', error=str(e))

@app.route('/receptionist/appointments')
@login_required
@role_required(['receptionist'])
def receptionist_appointments():
    try:
        # Get raw appointment data
        appointment_rows = db.session.query(
            Appointment.id, 
            Appointment.patient_id,
            Appointment.doctor_id,
            Appointment.date,
            Appointment.reason,
            Appointment.status,
            Appointment.notes,
            Appointment.created_at
        ).order_by(Appointment.date.desc()).all()
        
        # Transform the data with explicit loading of related models
        appointments = []
        for row in appointment_rows:
            appt = {
                'id': row[0],  # Access by index instead of attribute
                'patient_id': row[1],
                'doctor_id': row[2],
                'date': row[3],
                'reason': row[4],
                'status': row[5],
                'notes': row[6],
                'created_at': row[7]
            }
            
            # Explicitly load patient and doctor
            if appt['patient_id']:
                patient = User.query.get(appt['patient_id'])
                if patient:
                    appt['patient'] = {
                        'id': patient.id,
                        'first_name': patient.first_name,
                        'last_name': patient.last_name,
                        'email': patient.email
                    }
            
            if appt['doctor_id']:
                doctor = User.query.get(appt['doctor_id'])
                if doctor:
                    appt['doctor'] = {
                        'id': doctor.id,
                        'first_name': doctor.first_name,
                        'last_name': doctor.last_name
                    }
            
            appointments.append(appt)
        
        patients = User.query.filter_by(role='patient').all()
        doctors = User.query.filter_by(role='doctor').all()
        
        return render_template('receptionist/appointments.html', 
                              appointments=appointments,
                              patients=patients,
                              doctors=doctors,
                              datetime=datetime)
                              
    except Exception as e:
        app.logger.error(f"Error in receptionist_appointments: {str(e)}")
        flash(f'An error occurred: {str(e)}', 'danger')
        return redirect(url_for('receptionist_dashboard'))

@app.route('/receptionist/patients')
@login_required
@role_required(['receptionist'])
def receptionist_patients():
    patients = User.query.filter_by(role='patient').all()
    return render_template('receptionist/patients.html', patients=patients)

@app.route('/receptionist/patient/<int:patient_id>')
@login_required
@role_required(['receptionist'])
def view_patient(patient_id):
    try:
        patient = User.query.get_or_404(patient_id)
        if patient.role != 'patient':
            flash('Invalid patient ID', 'error')
            return redirect(url_for('receptionist_patients'))
        
        # Get medical records if they exist
        medical_records = MedicalRecord.query.filter_by(patient_id=patient_id).order_by(MedicalRecord.date.desc()).all()
        
        # Get appointment history with raw SQL to avoid ORM issues with missing columns
        appt_stmt = text("""
        SELECT id, patient_id, doctor_id, date, reason, status, notes, created_at
        FROM appointment
        WHERE patient_id = :patient_id
        ORDER BY date DESC
        """)
        
        appointment_rows = db.session.execute(appt_stmt, {"patient_id": patient_id}).fetchall()
        
        # Transform into a list of dictionaries for the template
        appointments = []
        doctor_ids = set()  # For collecting unique doctor IDs
        
        for row in appointment_rows:
            appt = {
                'id': row[0],
                'patient_id': row[1],
                'doctor_id': row[2],
                'date': safe_parse_date(row[3]),
                'reason': row[4],
                'status': row[5],
                'notes': row[6],
                'created_at': row[7]
            }
            
            # Create a compatible structure for the template
            appt['patient'] = patient
            
            # Keep track of doctor IDs to load
            if appt['doctor_id']:
                doctor_ids.add(appt['doctor_id'])
            
            appointments.append(appt)
        
        # Efficiently fetch all doctor information in one query
        doctors = User.query.filter(User.id.in_(doctor_ids)).all() if doctor_ids else []
        
        # Create a lookup dictionary for doctors
        doctor_lookup = {d.id: d for d in doctors}
        
        # Attach doctor objects to appointments
        for appt in appointments:
            if appt['doctor_id'] in doctor_lookup:
                appt['doctor'] = doctor_lookup[appt['doctor_id']]
        
        return render_template('receptionist/view_patient.html', 
                              patient=patient,
                              medical_records=medical_records,
                              appointments=appointments,
                              doctors=doctors)
    except Exception as e:
        app.logger.error(f"Error in view_patient route: {str(e)}")
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for('receptionist_patients'))

@app.route('/receptionist/patient/<int:patient_id>/book_appointment')
@login_required
@role_required(['receptionist'])
def book_patient_appointment(patient_id):
    patient = User.query.get_or_404(patient_id)
    if patient.role != 'patient':
        flash('Invalid patient ID', 'error')
        return redirect(url_for('receptionist_patients'))
    
    doctors = User.query.filter_by(role='doctor').all()
    return render_template('receptionist/book_patient_appointment.html', 
                          patient=patient,
                          doctors=doctors)

@app.route('/receptionist/patient/<int:patient_id>/add_appointment', methods=['POST'])
@login_required
@role_required(['receptionist'])
def add_patient_appointment(patient_id):
    try:
        # Validate patient
        patient = User.query.get_or_404(patient_id)
        if patient.role != 'patient':
            flash('Invalid patient ID', 'error')
            return redirect(url_for('receptionist_patients'))
        
        # Get form data with validation
        doctor_id = request.form.get('doctor_id')
        date_str = request.form.get('date')
        reason = request.form.get('reason')
        notes = request.form.get('notes', '')  # Default to empty string if not provided
        
        # Validate form data
        if not doctor_id or not date_str or not reason:
            flash('Please fill in all required fields', 'error')
            return redirect(url_for('book_patient_appointment', patient_id=patient_id))
            
        # Check if doctor exists
        doctor = User.query.get(doctor_id)
        if not doctor or doctor.role != 'doctor':
            flash('Invalid doctor selected', 'error')
            return redirect(url_for('book_patient_appointment', patient_id=patient_id))
        
        try:
            # Convert date string to datetime object
            date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date format', 'error')
            return redirect(url_for('book_patient_appointment', patient_id=patient_id))
        
        # Use raw SQL to insert the appointment to avoid column issues
        try:
            # First run column migration just in case
            add_missing_columns()
            
            # Use SQLAlchemy Core insert with only the columns we know exist
            stmt = text("""
            INSERT INTO appointment (patient_id, doctor_id, date, reason, status, notes, created_at)
            VALUES (:patient_id, :doctor_id, :date, :reason, :status, :notes, :created_at)
            """)
            
            result = db.session.execute(stmt, {
                "patient_id": patient_id,
                "doctor_id": doctor_id,
                "date": date,
                "reason": reason,
                "status": "scheduled",
                "notes": notes,
                "created_at": datetime.now()
            })
            
            db.session.commit()
            appointment_id = result.lastrowid  # Get the ID of the inserted row
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Database error while creating appointment: {str(e)}")
        
        # Try to create notifications, but don't fail if they can't be created
        try:
            # Create notification for the patient
            create_notification(
                patient_id,
                'New Appointment Scheduled',
                f'An appointment has been scheduled for you on {date.strftime("%Y-%m-%d %H:%M")}.',
                'info'
            )
            
            # Create notification for the doctor
            create_notification(
                doctor_id,
                'New Appointment Scheduled',
                f'A new appointment has been scheduled with {patient.first_name} {patient.last_name} on {date.strftime("%Y-%m-%d %H:%M")}.',
                'info'
            )
        except Exception as e:
            app.logger.error(f"Error creating notifications: {str(e)}")
            # Continue even if notifications fail
        
        flash('Appointment scheduled successfully', 'success')
        return redirect(url_for('view_patient', patient_id=patient_id))
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error in add_patient_appointment: {str(e)}", exc_info=True)
        flash(f'An error occurred while adding appointment: {str(e)}', 'error')
        return redirect(url_for('book_patient_appointment', patient_id=patient_id))

@app.route('/receptionist/view_appointment/<int:appointment_id>')
@login_required
@role_required(['receptionist'])
def receptionist_view_appointment(appointment_id):
    try:
        # Use raw SQL to get appointment details without problematic columns
        stmt = text("""
        SELECT id, patient_id, doctor_id, date, reason, status, notes, created_at
        FROM appointment
        WHERE id = :appointment_id
        """)
        
        result = db.session.execute(stmt, {"appointment_id": appointment_id}).fetchone()
        
        if not result:
            flash('Appointment not found', 'error')
            return redirect(url_for('receptionist_appointments'))
            
        # Create a dictionary to mimic the ORM object
        appointment = {
            'id': result[0],
            'patient_id': result[1],
            'doctor_id': result[2],
            'date': safe_parse_date(result[3]),
            'reason': result[4],
            'status': result[5],
            'notes': result[6],
            'created_at': result[7]
        }
        
        # Load related objects
        if appointment['patient_id']:
            patient = User.query.get(appointment['patient_id'])
            appointment['patient'] = patient
            
        if appointment['doctor_id']:
            doctor = User.query.get(appointment['doctor_id'])
            appointment['doctor'] = doctor
        
        # Get medical records related to this appointment if they exist
        medical_records = MedicalRecord.query.filter_by(appointment_id=appointment_id).all()
        
        return render_template('receptionist/view_appointment.html', 
                              appointment=appointment,
                              medical_records=medical_records)
    except Exception as e:
        app.logger.error(f"Error in receptionist_view_appointment: {str(e)}")
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for('receptionist_appointments'))

# Doctor routes
@app.route('/doctor/dashboard')
@login_required
@role_required(['doctor'])
def doctor_dashboard():
    try:
        doctor_id = session['user_id']
        today = datetime.now().date()
        
        # Use text() for safe SQL that only selects columns we know exist
        stmt = text("""
        SELECT id, patient_id, doctor_id, date, reason, status, notes, created_at 
        FROM appointment 
        WHERE doctor_id = :doctor_id AND date(date) = :today
        ORDER BY date
        """)
        
        today_results = db.session.execute(stmt, {"doctor_id": doctor_id, "today": today}).fetchall()
        
        # Convert to dictionaries for the template
        today_appointments = []
        for row in today_results:
            appt = {
                'id': row[0],
                'patient_id': row[1],
                'doctor_id': row[2],
                'date': safe_parse_date(row[3]),  # Use safe parsing function
                'reason': row[4],
                'status': row[5],
                'notes': row[6],
                'created_at': row[7]
            }
            
            # Load related patient
            if appt['patient_id']:
                patient = User.query.get(appt['patient_id'])
                appt['patient'] = patient
                
            today_appointments.append(appt)
        
        # Similar approach for upcoming appointments
        stmt = text("""
        SELECT id, patient_id, doctor_id, date, reason, status, notes, created_at 
        FROM appointment 
        WHERE doctor_id = :doctor_id AND date(date) > :today
        ORDER BY date
        """)
        
        upcoming_results = db.session.execute(stmt, {"doctor_id": doctor_id, "today": today}).fetchall()
        
        # Convert to dictionaries
        upcoming_appointments = []
        for row in upcoming_results:
            appt = {
                'id': row[0],
                'patient_id': row[1],
                'doctor_id': row[2],
                'date': safe_parse_date(row[3]),  # Use safe parsing function
                'reason': row[4],
                'status': row[5],
                'notes': row[6],
                'created_at': row[7]
            }
            
            # Load related patient
            if appt['patient_id']:
                patient = User.query.get(appt['patient_id'])
                appt['patient'] = patient
                
            upcoming_appointments.append(appt)
        
        # Get completed count with simple query
        completed_today_count = db.session.execute(
            text("""
            SELECT COUNT(*) FROM appointment 
            WHERE doctor_id = :doctor_id AND status = 'completed' AND date(date) = :today
            """),
            {"doctor_id": doctor_id, "today": today}
        ).scalar()
        
        return render_template('doctor/dashboard.html',
                             today_appointments=today_appointments,
                             upcoming_appointments=upcoming_appointments,
                             completed_today_count=completed_today_count)
                             
    except Exception as e:
        app.logger.error(f"Error in doctor_dashboard: {str(e)}", exc_info=True)
        flash('An error occurred. Please try again.', 'danger')
        return render_template('error.html', error=str(e))

@app.route('/doctor/appointments')
@login_required
@role_required(['doctor'])
def doctor_appointments():
    try:
        doctor_id = session['user_id']
        
        # Use text() for safe SQL that only selects columns we know exist
        stmt = text("""
        SELECT id, patient_id, doctor_id, date, reason, status, notes, created_at 
        FROM appointment 
        WHERE doctor_id = :doctor_id
        ORDER BY date DESC
        """)
        
        results = db.session.execute(stmt, {"doctor_id": doctor_id}).fetchall()
        
        # Convert to dictionaries
        appointments = []
        for row in results:
            appt = {
                'id': row[0],
                'patient_id': row[1],
                'doctor_id': row[2],
                'date': safe_parse_date(row[3]),  # Use safe parsing function
                'reason': row[4],
                'status': row[5],
                'notes': row[6],
                'created_at': row[7]
            }
            
            # Load related patient
            if appt['patient_id']:
                patient = User.query.get(appt['patient_id'])
                appt['patient'] = patient
                
            appointments.append(appt)
        
        return render_template('doctor/appointments.html', 
                              appointments=appointments, 
                              now=datetime.now)
    except Exception as e:
        app.logger.error(f"Error in doctor_appointments: {str(e)}")
        flash('An error occurred. Please try again.', 'danger')
        return redirect(url_for('doctor_dashboard'))

@app.route('/doctor/patients')
@login_required
@role_required(['doctor'])
def doctor_patients():
    doctor_id = session['user_id']
    # Get unique patients who have appointments with this doctor
    patients = User.query.join(Appointment, User.id == Appointment.patient_id)\
                        .filter(Appointment.doctor_id == doctor_id, User.role == 'patient')\
                        .distinct().all()
    return render_template('doctor/patients.html', patients=patients)

# Add doctor_add_medical_record route
@app.route('/doctor/add_medical_record', methods=['POST'])
@login_required
@role_required(['doctor'])
def doctor_add_medical_record():
    try:
        patient_id = request.form.get('patient_id')
        appointment_id = request.form.get('appointment_id') or None  # Handle empty strings
        diagnosis = request.form.get('diagnosis')
        treatment = request.form.get('treatment')
        prescription = request.form.get('prescription')
        notes = request.form.get('notes')
        
        # Validate patient exists
        patient = User.query.filter_by(id=patient_id, role='patient').first()
        if not patient:
            flash('Patient not found', 'danger')
            return redirect(url_for('doctor_patients'))
        
        # Create new medical record
        new_record = MedicalRecord(
            patient_id=patient_id,
            doctor_id=session['user_id'],
            appointment_id=appointment_id,
            diagnosis=diagnosis,
            treatment=treatment,
            prescription=prescription,
            notes=notes,
            date=datetime.now()
        )
        
        db.session.add(new_record)
        db.session.commit()
        
        flash('Medical record added successfully', 'success')
        return redirect(url_for('doctor_medical_records', patient_id=patient_id))
        
    except Exception as e:
        app.logger.error(f"Error adding medical record: {str(e)}")
        db.session.rollback()
        flash('An error occurred while adding the medical record', 'danger')
        return redirect(url_for('doctor_patients'))

# Add doctor_edit_medical_record route
@app.route('/doctor/edit_medical_record/<int:record_id>', methods=['POST'])
@login_required
@role_required(['doctor'])
def doctor_edit_medical_record(record_id):
    try:
        record = MedicalRecord.query.get_or_404(record_id)
        
        # Verify doctor owns this record
        if record.doctor_id != session['user_id']:
            flash('You do not have permission to edit this record', 'danger')
            return redirect(url_for('doctor_medical_records', patient_id=record.patient_id))
        
        # Update record fields
        record.diagnosis = request.form.get('diagnosis')
        record.treatment = request.form.get('treatment')
        record.prescription = request.form.get('prescription')
        record.notes = request.form.get('notes')
        
        db.session.commit()
        
        flash('Medical record updated successfully', 'success')
        return redirect(url_for('doctor_medical_records', patient_id=record.patient_id))
        
    except Exception as e:
        app.logger.error(f"Error updating medical record: {str(e)}")
        db.session.rollback()
        flash('An error occurred while updating the medical record', 'danger')
        return redirect(url_for('doctor_patients'))

# Update the doctor_medical_records route to handle date issues
@app.route('/doctor/medical_records')
@login_required
@role_required(['doctor'])
def doctor_medical_records():
    try:
        # Get patient_id from query parameter
        patient_id = request.args.get('patient_id')
        
        # If no patient_id provided, show patient list
        if not patient_id:
            patients = User.query.filter_by(role='patient').all()
            return render_template('doctor/patient_list.html', patients=patients)
        
        # Try to convert patient_id to integer
        try:
            patient_id = int(patient_id)
        except ValueError:
            flash('Invalid patient ID', 'danger')
            return redirect(url_for('doctor_patients'))
        
        # Fetch the patient from database
        patient = User.query.filter_by(id=patient_id, role='patient').first()
        if not patient:
            flash('Patient not found', 'danger')
            return redirect(url_for('doctor_patients'))
        
        # Get medical records directly with SQL to avoid ORM issues
        records_query = """
        SELECT mr.id, mr.patient_id, mr.doctor_id, mr.appointment_id, 
               mr.diagnosis, mr.treatment, mr.prescription, mr.notes, mr.date,
               u.first_name as doctor_first_name, u.last_name as doctor_last_name
        FROM medical_record mr
        LEFT JOIN user u ON mr.doctor_id = u.id
        WHERE mr.patient_id = :patient_id
        ORDER BY mr.date DESC
        """
        
        record_rows = db.session.execute(text(records_query), {"patient_id": patient_id}).fetchall()
        
        # Convert to list of dicts for the template
        records = []
        for row in record_rows:
            record = {
                'id': row.id,
                'patient_id': row.patient_id,
                'doctor_id': row.doctor_id,
                'appointment_id': row.appointment_id,
                'diagnosis': row.diagnosis,
                'treatment': row.treatment,
                'prescription': row.prescription,
                'notes': row.notes,
                'date': row.date,  # No parsing - template will handle string dates
                'doctor': {
                    'first_name': row.doctor_first_name,
                    'last_name': row.doctor_last_name
                },
                'appointment': None  # Will be set below if exists
            }
            records.append(record)
        
        # Get appointment data directly
        appointments_query = """
        SELECT a.id, a.patient_id, a.doctor_id, a.date, a.reason, a.status, a.notes
        FROM appointment a
        WHERE a.patient_id = :patient_id
        ORDER BY a.date DESC
        """
        
        appointment_rows = db.session.execute(text(appointments_query), {"patient_id": patient_id}).fetchall()
        
        # Convert to list of dicts for the template
        appointments = []
        for row in appointment_rows:
            appointment = {
                'id': row.id,
                'patient_id': row.patient_id,
                'doctor_id': row.doctor_id,
                'date': row.date,  # No parsing - template will handle string dates
                'reason': row.reason,
                'status': row.status,
                'notes': row.notes
            }
            appointments.append(appointment)
        
        # Set appointment info for each record if it exists
        for record in records:
            if record['appointment_id']:
                for appointment in appointments:
                    if appointment['id'] == record['appointment_id']:
                        record['appointment'] = appointment
                        break
        
        # Pass current datetime for template comparisons
        now = datetime.now()
        
        return render_template('doctor/medical_records.html', 
                              patient=patient, 
                              records=records,
                              appointments=appointments,
                              now=now)
                              
    except Exception as e:
        # Log the full error for debugging
        app.logger.error(f"Error in doctor_medical_records: {str(e)}", exc_info=True)
        # Show user-friendly error
        flash('An error occurred while retrieving medical records. Please try again.', 'danger')
        return redirect(url_for('doctor_patients'))

# Admin routes
@app.route('/admin/dashboard')
@login_required
@role_required(['admin'])
def admin_dashboard():
    try:
        # Count users by role (simpler queries that don't rely on problematic columns)
        users_count = User.query.count()
        patients_count = User.query.filter_by(role='patient').count()
        doctors_count = User.query.filter_by(role='doctor').count()
        receptionist_count = User.query.filter_by(role='receptionist').count()
        admin_count = User.query.filter_by(role='admin').count()
        
        # Use safe queries for appointments with error handling
        try:
            appointments_count = db.session.query(Appointment.id).count()
            scheduled_count = db.session.query(Appointment.id).filter(Appointment.status == 'scheduled').count()
            completed_count = db.session.query(Appointment.id).filter(Appointment.status == 'completed').count()
            cancelled_count = db.session.query(Appointment.id).filter(Appointment.status == 'cancelled').count()
        except Exception as e:
            app.logger.error(f"Error querying appointments: {str(e)}")
            appointments_count = 0
            scheduled_count = 0
            completed_count = 0
            cancelled_count = 0
        
        # Generate sample activities for the dashboard
        activities = [
            {
                'time': datetime.now().strftime('%H:%M:%S'),
                'username': 'System',
                'role': 'Admin',
                'action': 'Dashboard Access',
                'details': 'Admin dashboard was accessed',
                'status': 'Success'
            }
        ]
        
        # Get some recent users for activity display
        recent_users = User.query.order_by(User.created_at.desc()).limit(3).all()
        for user in recent_users:
            activities.append({
                'time': user.created_at.strftime('%H:%M:%S'),
                'username': user.username,
                'role': user.role.capitalize(),
                'action': 'User Registration',
                'details': f"New {user.role} account created",
                'status': 'Success'
            })
        
        return render_template('admin/dashboard.html', 
                             users_count=users_count, 
                             patients_count=patients_count,
                             doctors_count=doctors_count,
                             receptionist_count=receptionist_count,
                             admin_count=admin_count,
                             appointments_count=appointments_count,
                             scheduled_count=scheduled_count,
                             completed_count=completed_count,
                             cancelled_count=cancelled_count,
                             activities=activities,
                             datetime=datetime)
    except Exception as e:
        app.logger.error(f"Error in admin_dashboard: {str(e)}")
        flash(f"An error occurred: {str(e)}", "danger")
        return render_template('error.html', error=str(e))

@app.route('/admin/users')
@login_required
@role_required(['admin'])
def admin_users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@app.route('/admin/add_user', methods=['POST'])
@login_required
@role_required(['admin'])
def add_user():
    username = request.form.get('username')
    password = request.form.get('password')
    email = request.form.get('email')
    role = request.form.get('role')
    first_name = request.form.get('first_name')
    last_name = request.form.get('last_name')
    
    # Check if username or email exists
    if User.query.filter_by(username=username).first():
        flash('Username already exists', 'error')
        return redirect(url_for('admin_users'))
    
    if User.query.filter_by(email=email).first():
        flash('Email already exists', 'error')
        return redirect(url_for('admin_users'))
    
    # Create new user
    new_user = User(
        username=username,
        password=generate_password_hash(password),
        email=email,
        role=role,
        first_name=first_name,
        last_name=last_name
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    flash(f'New {role} added successfully', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/reports')
@login_required
@role_required(['admin'])
def admin_reports():
    # Simplified reports route that just renders the template
    # without any chart data preparation
    return render_template('admin/reports.html')

@app.route('/edit_user/<int:user_id>', methods=['POST'])
@login_required
@role_required(['admin'])
def edit_user(user_id):
    try:
        # Get the user to edit
        user = User.query.get_or_404(user_id)
        
        # Update user data from form
        user.first_name = request.form['first_name']
        user.last_name = request.form['last_name']
        user.username = request.form['username']
        user.email = request.form['email']
        user.phone = request.form.get('phone', '')
        user.role = request.form['role']
        
        # Update password if provided
        new_password = request.form.get('new_password')
        if new_password:
            user.password_hash = generate_password_hash(new_password)
        
        # Save changes to database
        user.updated_at = datetime.now()
        db.session.commit()
        
        flash('User information updated successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating user: {str(e)}', 'danger')
    
    return redirect(url_for('admin_users'))

@app.route('/delete_user/<int:user_id>', methods=['POST'])
@login_required
@role_required(['admin'])
def delete_user(user_id):
    try:
        # Prevent admins from deleting themselves
        if user_id == session['user_id']:
            flash('You cannot delete your own account', 'danger')
            return redirect(url_for('admin_users'))
            
        # Get the user to delete
        user = User.query.get_or_404(user_id)
        
        # Get the username for the confirmation message
        username = user.username
        
        # Delete the user's related records first to maintain database integrity
        
        # Delete user's notifications
        Notification.query.filter_by(user_id=user_id).delete()
        
        # Handle appointments for doctors and patients
        if user.role == 'doctor':
            # For doctors, either reassign or delete appointments
            doctor_appointments = Appointment.query.filter_by(doctor_id=user_id).all()
            for appointment in doctor_appointments:
                # Option: Delete the appointment
                db.session.delete(appointment)
                # Alternative: Update appointments to have no doctor (not implemented here)
        
        if user.role == 'patient':
            # Delete patient's appointments
            patient_appointments = Appointment.query.filter_by(patient_id=user_id).all()
            for appointment in patient_appointments:
                db.session.delete(appointment)
            
            # Delete patient's medical records
            MedicalRecord.query.filter_by(patient_id=user_id).delete()
        
        # Now delete the user
        db.session.delete(user)
        db.session.commit()
        
        flash(f'User "{username}" has been deleted successfully', 'success')
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error deleting user: {str(e)}")
        flash(f'Error deleting user: {str(e)}', 'danger')
    
    return redirect(url_for('admin_users'))

# Logout route
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

# Search functionality
@app.route('/search/patients')
@login_required
@role_required(['doctor', 'receptionist', 'admin'])
def search_patients():
    query = request.args.get('q', '')
    if not query:
        return jsonify([])
    patients = User.query.filter(
        User.role == 'patient',
        (User.first_name.like(f'%{query}%') | User.last_name.like(f'%{query}%') | User.email.like(f'%{query}%'))
    ).limit(10).all()
    result = []
    for patient in patients:
        result.append({
            'id': patient.id,
            'name': f"{patient.first_name} {patient.last_name}",
            'email': patient.email
        })
    return jsonify(result)
        
# Create seed data for testing
@app.route('/admin/seed-data')
@login_required
@role_required(['admin'])
def seed_data():
    # Create users if none exist
    if User.query.count() == 1:  # Only the admin exists
        # Create a doctor
        doctor = User(
            username='doctor',
            password=generate_password_hash('doctor123'),
            email='doctor@example.com',
            role='doctor',
            first_name='John',
            last_name='Smith',
            created_at=datetime.utcnow()
        )
        # Create a receptionist
        receptionist = User(
            username='receptionist',
            password=generate_password_hash('receptionist123'),
            email='receptionist@example.com',
            role='receptionist',
            first_name='Sarah',
            last_name='Johnson',
            created_at=datetime.utcnow()
        )
        # Create a patient
        patient = User(
            username='patient',
            password=generate_password_hash('patient123'),
            email='patient@example.com',
            role='patient',
            first_name='Michael',
            last_name='Brown',
            created_at=datetime.utcnow()
        )
        db.session.add_all([doctor, receptionist, patient])
        db.session.commit()
        # Create some appointments
        today = datetime.utcnow()
        # Past appointment
        past_appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor.id,
            date=datetime(today.year, today.month, today.day - 5, 10, 0),
            reason='Regular Checkup',
            status='completed'
        )
        # Today's appointment
        today_appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor.id,
            date=datetime(today.year, today.month, today.day, 14, 30),
            reason='Tooth Pain',
            status='scheduled'
        )
        # Future appointment
        future_appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor.id,
            date=datetime(today.year, today.month, today.day + 5, 11, 0),
            reason='Cavity Filling',
            status='scheduled'
        )
        db.session.add_all([past_appointment, today_appointment, future_appointment])
        db.session.commit()
        flash('Test data has been created successfully', 'success')
    else:
        flash('Test data already exists', 'info')
        
    return redirect(url_for('admin_dashboard'))

@app.route('/initialize_admin', methods=['GET'])
def initialize_admin():
    # Check if admin already exists
    admin = User.query.filter_by(role='admin').first()
    if admin:
        flash('Admin already exists', 'info')
        return redirect(url_for('index'))
    # Create admin user with all required fields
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
    flash('Admin user has been created. Username: admin, Password: admin123', 'success')
    return redirect(url_for('login'))

@app.route('/initialize_database')
def initialize_database_route():
    """Route to manually initialize the database"""
    try:
        with app.app_context():
            # Create all tables
            db.create_all()
            
            # Check if admin exists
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
                message = "Database initialized and admin user created successfully. Username: admin, Password: admin123"
            else:
                message = "Database initialized successfully. Admin user already exists."
        
        return f"""
        <html>
        <head><title>Database Initialized</title></head>
        <body>
            <h1>Database Initialization</h1>
            <p>{message}</p>
            <p><a href="/login">Go to login page</a></p>
        </body>
        </html>
        """
    except Exception as e:
        return f"""
        <html>
        <head><title>Database Initialization Error</title></head>
        <body>
            <h1>Database Initialization Failed</h1>
            <p>Error: {str(e)}</p>
        </body>
        </html>
        """

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    # First, make sure the database has the required columns
    add_missing_columns()
    
    if request.method == 'POST':
        try:
            username = request.form.get('username')
            password = request.form.get('password')
            
            # Debug logging
            print(f"Login attempt for username: {username}")
            
            # Check if database tables exist
            engine = db.engine
            inspector = db.inspect(engine)
            tables = inspector.get_table_names()
            print(f"Available database tables: {tables}")
            
            user = User.query.filter_by(username=username).first()
            
            if user and check_password_hash(user.password, password):
                session['user_id'] = user.id
                session['role'] = user.role
                session['username'] = user.username
                flash('Login successful', 'success')
                return redirect(url_for('dashboard'))
            
            flash('Invalid username or password', 'error')
        except Exception as e:
            flash(f'Error during login: {str(e)}', 'error')
            print(f"Login error: {str(e)}")
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        email = request.form.get('email')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        role = request.form.get('role', 'patient')  # Default to patient if not provided
        
        # Validate role
        if role not in ['patient', 'doctor', 'receptionist', 'admin']:
            flash('Invalid role selected', 'error')
            return render_template('register.html')
        
        # Check if username or email exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'error')
            return render_template('register.html')
        
        # Create new user with selected role
        new_user = User(
            username=username,
            password=generate_password_hash(password),
            email=email,
            role=role,
            first_name=first_name,
            last_name=last_name
        )
        
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    if session['role'] == 'patient':
        return redirect(url_for('patient_dashboard'))
    elif session['role'] == 'receptionist':
        return redirect(url_for('receptionist_dashboard'))
    elif session['role'] == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif session['role'] == 'doctor':
        return redirect(url_for('doctor_dashboard'))

# API endpoints for real-time chart data
@app.route('/api/stats/appointments')
@login_required
@role_required(['admin'])
def api_appointments_stats():
    try:
        period = request.args.get('period', 'monthly')
        
        # Generate sample data based on period
        # In a real application, this would query the database
        labels = []
        data = []
        
        if period == 'weekly':
            # Last 8 weeks
            for i in range(7, -1, -1):
                date = datetime.now() - timedelta(days=i*7)
                labels.append(f"Week {8-i}")
                # Random data with realistic trend (more recent appointments trend higher)
                data.append(random.randint(10, 20) + (8-i)*2)
        elif period == 'yearly':
            # Last 5 years
            current_year = datetime.now().year
            for i in range(4, -1, -1):
                year = current_year - i
                labels.append(str(year))
                # Random data with a general upward trend for business growth
                base = 400 + (4-i)*50
                data.append(random.randint(base, base+100))
        else:  # monthly
            # Last 12 months
            for i in range(11, -1, -1):
                date = datetime.now() - timedelta(days=i*30)
                labels.append(date.strftime('%b %Y'))
                # Random data with some seasonality (busier in summer and winter)
                month = date.month
                seasonal_factor = 1.2 if month in [6, 7, 8, 12, 1] else 1.0
                data.append(int(random.randint(30, 50) * seasonal_factor))
        
        return jsonify({
            'labels': labels,
            'data': data
        })
    except Exception as e:
        app.logger.error(f"Error in api_appointments_stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/treatments')
@login_required
@role_required(['admin'])
def api_treatments_stats():
    try:
        # Realistic treatment types and distribution
        treatments = ['Cleaning', 'Filling', 'Root Canal', 'Extraction', 'Checkup', 'Orthodontic']
        
        # Consistent baseline with small variations to simulate real-time changes
        base_values = [65, 59, 30, 45, 80, 20]
        data = [max(5, val + random.randint(-5, 5)) for val in base_values]
        
        return jsonify({
            'labels': treatments,
            'data': data
        })
    except Exception as e:
        app.logger.error(f"Error in api_treatments_stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/doctor-performance')
@login_required
@role_required(['admin'])
def api_doctor_performance():
    try:
        # Sample doctors
        doctors = ['Dr. Smith', 'Dr. Johnson', 'Dr. Williams']
        
        # Performance categories
        categories = ['Appointments', 'Patient Satisfaction', 'Treatments', 'Efficiency', 'Revenue']
        
        # Generate realistic performance data for each doctor
        datasets = []
        for _ in doctors:
            # Base values between 70-95 with small variations
            datasets.append([random.randint(70, 95) for _ in categories])
        
        return jsonify({
            'doctors': doctors,
            'categories': categories,
            'datasets': datasets
        })
    except Exception as e:
        app.logger.error(f"Error in api_doctor_performance: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/demographics')
@login_required
@role_required(['admin'])
def api_demographics():
    try:
        # Age groups
        labels = ['Under 18', '18-30', '31-45', '46-60', 'Over 60']
        
        # Realistic distribution with small variations
        base_values = [15, 25, 30, 20, 10]
        data = [max(5, val + random.randint(-2, 2)) for val in base_values]
        
        return jsonify({
            'labels': labels,
            'data': data
        })
    except Exception as e:
        app.logger.error(f"Error in api_demographics: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/revenue')
@login_required
@role_required(['admin'])
def api_revenue():
    try:
        # Months
        labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        
        # Current year data - realistic dental clinic monthly revenue
        current_year_base = [8000, 7500, 9000, 8500, 10000, 12000, 11000, 10500, 9500, 9000, 8500, 10000]
        current_year_data = [max(5000, val + random.randint(-500, 500)) for val in current_year_base]
        
        # Previous year data - slightly lower than current year
        previous_year_data = [int(val * 0.9) + random.randint(-300, 300) for val in current_year_base]
        
        return jsonify({
            'labels': labels,
            'currentYearData': current_year_data,
            'previousYearData': previous_year_data
        })
    except Exception as e:
        app.logger.error(f"Error in api_revenue: {str(e)}")
        return jsonify({'error': str(e)}), 500

# API endpoints for admin dashboard real-time data
@app.route('/api/admin/statistics')
@login_required
@role_required(['admin'])
def api_admin_statistics():
    try:
        # Get current counts from the database
        users_count = User.query.count()
        patients_count = User.query.filter_by(role='patient').count()
        doctors_count = User.query.filter_by(role='doctor').count()
        appointments_count = Appointment.query.count()
        
        statistics = {
            'users_count': users_count,
            'patients_count': patients_count,
            'doctors_count': doctors_count,
            'appointments_count': appointments_count
        }
        
        return jsonify({'success': True, 'statistics': statistics})
    except Exception as e:
        app.logger.error(f"Error in api_admin_statistics: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/admin/activities')
@login_required
@role_required(['admin'])
def api_admin_activities():
    try:
        # This would typically fetch from a system activity log table
        # For now, we'll generate sample activities based on real users
        
        # Get real users from the database
        users = User.query.all()
        appointments = Appointment.query.order_by(Appointment.date.desc()).limit(10).all()
        
        activities = []
        current_time = datetime.now()
        
        # Create activities based on actual user logins
        for i, user in enumerate(users[:5]):
            activities.append({
                'time': (current_time - timedelta(minutes=random.randint(1, 60))).strftime('%H:%M:%S'),
                'username': user.username,
                'role': user.role.capitalize(),
                'action': 'Login',
                'details': f"User logged in from IP 192.168.1.{random.randint(10, 250)}",
                'status': 'Success',
                'is_new': i == 0  # First one is new
            })
        
        # Create activities based on actual appointments
        for i, appointment in enumerate(appointments[:5]):
            time_offset = random.randint(5, 120)
            action = random.choice(['Created', 'Updated', 'Viewed'])
            activities.append({
                'time': (current_time - timedelta(minutes=time_offset)).strftime('%H:%M:%S'),
                'username': appointment.patient.username if appointment.patient else 'Unknown',
                'role': 'Patient',
                'action': f"Appointment {action}",
                'details': f"Appointment on {appointment.date.strftime('%Y-%m-%d %H:%M')} with Dr. {appointment.doctor.last_name if appointment.doctor else 'Unknown'}",
                'status': 'Success',
                'is_new': False
            })
            
            # Add doctor activity for the same appointment
            if appointment.doctor and random.random() < 0.7:  # 70% chance
                activities.append({
                    'time': (current_time - timedelta(minutes=time_offset-2)).strftime('%H:%M:%S'),
                    'username': appointment.doctor.username,
                    'role': 'Doctor',
                    'action': 'Appointment Details Viewed',
                    'details': f"Viewed appointment details for patient {appointment.patient.last_name if appointment.patient else 'Unknown'}",
                    'status': 'Success',
                    'is_new': False
                })
        
        # Sort activities by time (newest first)
        activities.sort(key=lambda x: x['time'], reverse=True)
        
        return jsonify({'success': True, 'activities': activities})
    except Exception as e:
        app.logger.error(f"Error in api_admin_activities: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/admin/active-users')
@login_required
@role_required(['admin'])
def api_admin_active_users():
    try:
        # In a real application, this would track user sessions
        # For this example, we'll select a random subset of actual users
        
        all_users = User.query.all()
        active_count = min(len(all_users), 8) # At most 8 active users
        
        active_users = random.sample(all_users, active_count)
        
        users_data = []
        for user in active_users:
            users_data.append({
                'username': user.username,
                'role': user.role.capitalize(),
                'last_activity': f"{random.randint(1, 30)} mins ago"



            })
        
        return jsonify({'success': True, 'users': users_data})
    except Exception as e:
       
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/admin/user-distribution')
@login_required
@role_required(['admin'])
def api_admin_user_distribution():
    try:
        # Get actual user role distribution
        admin_count = User.query.filter_by(role='admin').count()
        doctor_count = User.query.filter_by(role='doctor').count()
        patient_count = User.query.filter_by(role='patient').count()
        receptionist_count = User.query.filter_by(role='receptionist').count()
        
        labels = ['Admin', 'Doctor', 'Patient', 'Receptionist']
        data = [admin_count, doctor_count, patient_count, receptionist_count]
        
        return jsonify({
            'success': True,
            'labels': labels,
            'data': data
        })
    except Exception as e:
        app.logger.error(f"Error in api_admin_user_distribution: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/admin/appointment-status')
@login_required
@role_required(['admin'])
def api_admin_appointment_status():
    try:
        # Get appointment counts by status
        scheduled_count = Appointment.query.filter_by(status='scheduled').count()
        completed_count = Appointment.query.filter_by(status='completed').count()
        cancelled_count = Appointment.query.filter_by(status='cancelled').count()
        
        labels = ['Scheduled', 'Completed', 'Cancelled']
        data = [scheduled_count, completed_count, cancelled_count]
        
        return jsonify({
            'success': True,
            'labels': labels,
            'data': data
        })
    except Exception as e:
        app.logger.error(f"Error in api_admin_appointment_status: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})
        
@app.route('/patient/view_appointment/<int:appointment_id>')
@login_required
@role_required(['patient'])
def patient_view_appointment(appointment_id):
    try:
        user_id = session['user_id']
        
        # Use raw SQL to get appointment details without problematic columns
        stmt = text("""
        SELECT id, patient_id, doctor_id, date, reason, status, notes, created_at
        FROM appointment
        WHERE id = :appointment_id AND patient_id = :patient_id
        """)
        
        result = db.session.execute(stmt, {
            "appointment_id": appointment_id,
            "patient_id": user_id
        }).fetchone()
        
        if not result:
            flash('Appointment not found or you do not have permission to view it', 'error')
            return redirect(url_for('patient_appointments'))
            
        # Create a dictionary to mimic the ORM object
        appointment = {
            'id': result[0],
            'patient_id': result[1],
            'doctor_id': result[2],
            'date': safe_parse_date(result[3]),
            'reason': result[4],
            'status': result[5],
            'notes': result[6],
            'created_at': result[7]
        }
        
        # Get patient and doctor details
        patient = User.query.get(user_id)
        
        # Load doctor information if available
        doctor = None
        if appointment['doctor_id']:
            doctor = User.query.get(appointment['doctor_id'])
            appointment['doctor'] = doctor
        
        # Get any medical records related to this appointment
        medical_records = MedicalRecord.query.filter_by(appointment_id=appointment_id, patient_id=user_id).all()
        
        return render_template('patient/view_appointment.html',
                              appointment=appointment,
                              patient=patient,
                              doctor=doctor,
                              medical_records=medical_records)
    
    except Exception as e:
        app.logger.error(f"Error in patient_view_appointment: {str(e)}")
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for('patient_appointments'))

@app.route('/patient/upload_profile_picture', methods=['POST'])
@login_required
@role_required(['patient'])
def upload_profile_picture():
    try:
        # Check if the post request has a file part
        if 'profile_picture' not in request.files:
            flash('No file selected', 'error')
            return redirect(url_for('patient_profile'))
            
        file = request.files['profile_picture']
        
        # If user does not select file, browser also submits an empty part without filename
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(url_for('patient_profile'))
            
        # Check if the file is an allowed extension
        if file and allowed_file(file.filename):
            # Secure the filename to prevent security issues
            filename = secure_filename(file.filename)
            
            # Get current time to add to filename to make it unique
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            
            # Create a unique filename with timestamp
            unique_filename = f"{timestamp}_{filename}"
            
            # Ensure the upload folder exists
            upload_folder = os.path.join(app.root_path, 'static/uploads/profile_pictures')
            os.makedirs(upload_folder, exist_ok=True)
            
            # Save the file
            file_path = os.path.join(upload_folder, unique_filename)
            file.save(file_path)
            
            # Update the user's profile picture in the database
            user_id = session['user_id']
            user = User.query.get(user_id)
            
            # Store the relative path to access the image later
            user.profile_picture = f"uploads/profile_pictures/{unique_filename}"
            db.session.commit()
            
            flash('Profile picture uploaded successfully', 'success')
        else:
            flash('Invalid file type. Please upload a valid image file.', 'error')
            
        return redirect(url_for('patient_profile'))
        
    except Exception as e:
        app.logger.error(f"Error uploading profile picture: {str(e)}")
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for('patient_profile'))

# Add this helper function to check if a file has an allowed extension
def allowed_file(filename):
    # Only allow certain image file extensions
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(20))
    date_of_birth = db.Column(db.Date)
    address = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.now)
    is_active = db.Column(db.Boolean, default=True)
    
    # Fix relationship definitions to avoid conflicts
    # Patient's appointments (one-to-many)
    appointments_as_patient = db.relationship('Appointment', 
                                   foreign_keys='Appointment.patient_id', 
                                   backref='patient', lazy=True)
    
    # Doctor's appointments (one-to-many)
    appointments_as_doctor = db.relationship('Appointment', 
                                  foreign_keys='Appointment.doctor_id', 
                                  backref='doctor', lazy=True)
    
    # Patient's medical records (one-to-many)
    medical_records_as_patient = db.relationship('MedicalRecord', 
                                        foreign_keys='MedicalRecord.patient_id',
                                        backref='patient', lazy=True)
    
    # Doctor's created medical records (one-to-many)
    medical_records_as_doctor = db.relationship('MedicalRecord', 
                                       foreign_keys='MedicalRecord.doctor_id',
                                       backref='doctor', lazy=True)

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    reason = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='scheduled')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    completed_by = db.Column(db.Integer, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # The relationships are defined in the User model

class MedicalRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), nullable=True)
    diagnosis = db.Column(db.String(255), nullable=False)
    treatment = db.Column(db.Text, nullable=False)
    prescription = db.Column(db.Text)
    notes = db.Column(db.Text)
    date = db.Column(db.DateTime, default=datetime.now)
    
    # Relationship to appointment - define with a clear name that won't conflict
    appointment = db.relationship('Appointment', backref='medical_records')
    # Other relationships are defined in the User model

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    title = db.Column(db.String(100), nullable=True)
    notification_type = db.Column(db.String(20), default='info')
    
    # Relationship
    user = db.relationship('User', backref=db.backref('notifications', lazy=True))

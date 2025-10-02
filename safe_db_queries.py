from sqlalchemy import text
from flask import current_app as app
from datetime import datetime

def get_appointments_safe(db, patient_id=None, doctor_id=None, status=None):
    """
    Safely get appointments without relying on columns that might not exist
    """
    query = """
    SELECT id, patient_id, doctor_id, date, reason, status, notes, created_at
    FROM appointment
    WHERE 1=1
    """
    
    params = {}
    
    if patient_id:
        query += " AND patient_id = :patient_id"
        params['patient_id'] = patient_id
        
    if doctor_id:
        query += " AND doctor_id = :doctor_id"
        params['doctor_id'] = doctor_id
        
    if status:
        query += " AND status = :status"
        params['status'] = status
        
    query += " ORDER BY date DESC"
    
    try:
        result = db.session.execute(text(query), params)
        appointments = []
        
        for row in result:
            appointment = {
                'id': row[0],
                'patient_id': row[1],
                'doctor_id': row[2],
                'date': row[3],
                'reason': row[4],
                'status': row[5],
                'notes': row[6],
                'created_at': row[7]
            }
            appointments.append(appointment)
            
        return appointments
    except Exception as e:
        app.logger.error(f"Error in get_appointments_safe: {str(e)}")
        return []

def create_notification(db, user_id, message):
    """
    Safely create a notification without relying on columns that might not exist
    """
    try:
        # Use basic SQL to insert without the is_read column if it doesn't exist
        query = """
        INSERT INTO notification (user_id, message, created_at)
        VALUES (:user_id, :message, :created_at)
        """
        
        db.session.execute(text(query), {
            'user_id': user_id,
            'message': message,
            'created_at': datetime.now()
        })
        
        db.session.commit()
        return True
    except Exception as e:
        app.logger.error(f"Error in create_notification: {str(e)}")
        db.session.rollback()
        return False

"""
API Endpoints for the Dental Clinic System
"""

from flask import Blueprint, jsonify, request
from models import User

# Create blueprint for API
api = Blueprint('api', __name__)

@api.route('/api/doctors', methods=['GET'])
def get_doctors():
    """API endpoint to get all doctors"""
    try:
        # Query all users with doctor role
        doctors = User.query.filter_by(role='doctor').all()
        
        return jsonify({
            'success': True,
            'doctors': [
                {
                    'id': doctor.id,
                    'first_name': doctor.first_name,
                    'last_name': doctor.last_name,
                    'email': doctor.email
                }
                for doctor in doctors
            ]
        })
    except Exception as e:
        print(f"Error fetching doctors: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@api.route('/api/doctors/<int:doctor_id>', methods=['GET'])
def get_doctor(doctor_id):
    """API endpoint to get a specific doctor"""
    try:
        doctor = User.query.filter_by(id=doctor_id, role='doctor').first()
        
        if not doctor:
            return jsonify({
                'success': False,
                'message': 'Doctor not found'
            }), 404
            
        return jsonify({
            'success': True,
            'doctor': {
                'id': doctor.id,
                'first_name': doctor.first_name,
                'last_name': doctor.last_name,
                'email': doctor.email
            }
        })
    except Exception as e:
        print(f"Error fetching doctor: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

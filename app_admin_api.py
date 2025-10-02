"""
Admin API Endpoints for the Dental Clinic System
Includes debugging and monitoring features
"""

from flask import Blueprint, request, jsonify, session
import datetime
import json
import os

# Create blueprint for admin API
admin_api = Blueprint('admin_api', __name__)

# Store debug logs in memory (will reset when server restarts)
debug_logs = []

# Maximum number of logs to keep in memory
MAX_LOGS = 1000

@admin_api.route('/api/admin/debug-log', methods=['POST'])
def add_debug_log():
    """Endpoint to add a debug log from frontend"""
    # Only accept if user is logged in
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Authentication required'}), 401
    
    # Get log data from request
    log_data = request.json
    
    # Add username and user_id to log
    log_data['username'] = session.get('username', 'Unknown')
    log_data['user_id'] = session.get('user_id', 0)
    
    # Add server timestamp
    log_data['server_timestamp'] = datetime.datetime.now().isoformat()
    
    # Add to in-memory logs
    debug_logs.append(log_data)
    
    # Trim logs if exceeding maximum
    if len(debug_logs) > MAX_LOGS:
        debug_logs.pop(0)  # Remove oldest log
    
    # Also log to file for persistence
    try:
        log_dir = os.path.join(os.path.dirname(__file__), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, 'debug_logs.jsonl')
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_data) + '\n')
    except Exception as e:
        print(f"Failed to write debug log to file: {e}")
    
    return jsonify({'success': True})

@admin_api.route('/api/admin/debug-logs', methods=['GET'])
def get_debug_logs():
    """Endpoint to retrieve debug logs"""
    # Only allow admin role to access logs
    if session.get('role') != 'admin':
        return jsonify({'success': False, 'message': 'Admin access required'}), 403
    
    return jsonify({
        'success': True,
        'logs': debug_logs,
        'count': len(debug_logs)
    })

@admin_api.route('/api/doctors', methods=['GET'])
def get_doctors():
    """API endpoint to get all doctors"""
    from models import User  # Import here to avoid circular imports
    
    try:
        doctors = User.query.filter_by(role='doctor').all()
        
        return jsonify({
            'success': True,
            'doctors': [
                {
                    'id': doctor.id,
                    'first_name': doctor.first_name,
                    'last_name': doctor.last_name,
                    'email': doctor.email,
                    'is_active': True  # Add more fields as needed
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

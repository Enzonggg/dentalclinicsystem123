/**
 * Appointment Completion Handler
 * Handles the functionality for marking appointments as complete
 */

// Appointment completion functionality
document.addEventListener('DOMContentLoaded', function() {
    // Complete appointment buttons
    const completeButtons = document.querySelectorAll('.complete-appointment-btn');
    
    completeButtons.forEach(button => {
        button.addEventListener('click', function() {
            const appointmentId = this.getAttribute('data-appointment-id');
            completeAppointment(appointmentId);
        });
    });

    // Status update buttons
    const statusButtons = document.querySelectorAll('.update-status-btn');
    
    statusButtons.forEach(button => {
        button.addEventListener('click', function() {
            const appointmentId = this.getAttribute('data-appointment-id');
            const status = this.getAttribute('data-status');
            updateAppointmentStatus(appointmentId, status);
        });
    });
});

function completeAppointment(appointmentId) {
    if (confirm('Are you sure you want to mark this appointment as completed?')) {
        updateAppointmentStatus(appointmentId, 'completed');
    }
}

function updateAppointmentStatus(appointmentId, status) {
    fetch(`/api/appointments/${appointmentId}/status`, {
        method: 'POST', // Use POST instead of PUT
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            status: status
        }),
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            alert(`Appointment ${status} successfully!`);
            window.location.reload();
        } else {
            alert('Failed to update appointment: ' + data.message);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('An error occurred while updating the appointment.');
    });
}

/**
 * Doctor Appointment Management
 * Comprehensive functionality for appointment status management
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all appointment action buttons
    initAppointmentButtons();
    
    // Add event listeners for tab changes to reinitialize buttons
    const tabButtons = document.querySelectorAll('[data-bs-toggle="tab"]');
    tabButtons.forEach(button => {
        button.addEventListener('shown.bs.tab', function (event) {
            // Re-initialize buttons when switching tabs
            initAppointmentButtons();
        });
    });
    
    // Initialize search functionality if search input exists
    const searchInput = document.getElementById('searchAppointment');
    if (searchInput) {
        initAppointmentSearch(searchInput);
    }
});

/**
 * Initialize all appointment action buttons
 */
function initAppointmentButtons() {
    // Complete appointment buttons
    const completeButtons = document.querySelectorAll('.complete-appointment-btn');
    completeButtons.forEach(button => {
        // Remove existing event listeners by cloning and replacing
        const newButton = button.cloneNode(true);
        button.parentNode.replaceChild(newButton, button);
        
        newButton.addEventListener('click', function() {
            const appointmentId = this.getAttribute('data-appointment-id');
            if (confirm('Are you sure you want to mark this appointment as completed?')) {
                updateAppointmentStatus(appointmentId, 'completed');
            }
        });
    });

    // General status update buttons
    const statusButtons = document.querySelectorAll('.update-status-btn');
    statusButtons.forEach(button => {
        // Remove existing event listeners by cloning and replacing
        const newButton = button.cloneNode(true);
        button.parentNode.replaceChild(newButton, button);
        
        newButton.addEventListener('click', function() {
            const appointmentId = this.getAttribute('data-appointment-id');
            const status = this.getAttribute('data-status');
            if (confirm(`Are you sure you want to mark this appointment as ${status}?`)) {
                updateAppointmentStatus(appointmentId, status);
            }
        });
    });
}

/**
 * Initialize appointment search functionality
 */
function initAppointmentSearch(searchInput) {
    searchInput.addEventListener('keyup', function() {
        const filter = this.value.toLowerCase();
        const tables = document.querySelectorAll('.tab-pane table');
        
        tables.forEach(table => {
            const rows = table.querySelectorAll('tbody tr');
            rows.forEach(row => {
                let textContent = '';
                row.querySelectorAll('td').forEach(cell => {
                    textContent += cell.textContent.toLowerCase() + ' ';
                });
                
                if (textContent.includes(filter)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    });
}

/**
 * Update appointment status - first try POST method, then fall back to PUT if needed
 */
function updateAppointmentStatus(appointmentId, status) {
    // Try POST method first
    fetch(`/api/appointments/${appointmentId}/status`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            status: status
        }),
    })
    .then(response => {
        if (!response.ok) {
            console.log('POST method returned error, trying PUT...');
            // If POST fails, try PUT as fallback
            return fetch(`/api/appointments/${appointmentId}/status`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    status: status
                }),
            });
        }
        return response;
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
            alert('Failed to update appointment: ' + (data.message || 'Unknown error'));
        }
    })
    .catch(error => {
        console.error('Error updating appointment status:', error);
        alert(`An error occurred while updating the appointment status. Please try again later.`);
    });
}

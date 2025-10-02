/**
 * Appointment Booking Debugger
 * This script helps diagnose doctor loading issues in the appointment booking form
 */

// Enable debugging mode
const DEBUG_MODE = true;
const LOG_TO_ADMIN = true;

// Store logs in memory
const debugLogs = [];

// Log a debug message
function logDebug(action, details = {}) {
    const timestamp = new Date().toISOString();
    const log = {
        timestamp,
        action,
        details,
        url: window.location.href
    };
    
    // Add to in-memory logs
    debugLogs.push(log);
    
    // Console log if debugging enabled
    if (DEBUG_MODE) {
        console.log(`[AppointmentDebug] ${action}`, details);
    }
    
    // Send to admin if enabled
    if (LOG_TO_ADMIN) {
        sendLogToAdmin(log);
    }
    
    return log;
}

// Send log to admin endpoint
function sendLogToAdmin(log) {
    fetch('/api/admin/debug-log', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(log),
        // Don't wait for response or catch errors
        // This is fire-and-forget logging
    }).catch(err => {
        if (DEBUG_MODE) {
            console.error('Error sending log to admin:', err);
        }
    });
}

// Initialize the debugger
function initializeDebugger() {
    logDebug('Debugger initialized');
    
    // Monitor doctor select
    const doctorSelect = document.getElementById('doctor_id');
    if (doctorSelect) {
        logDebug('Doctor select found', { 
            optionsCount: doctorSelect.options.length,
            options: Array.from(doctorSelect.options).map(o => ({
                value: o.value,
                text: o.text,
                disabled: o.disabled
            }))
        });
        
        // Monitor changes to doctor select
        doctorSelect.addEventListener('change', () => {
            logDebug('Doctor selection changed', {
                selectedIndex: doctorSelect.selectedIndex,
                selectedValue: doctorSelect.value,
                selectedText: doctorSelect.options[doctorSelect.selectedIndex]?.text
            });
        });
    } else {
        logDebug('Doctor select not found on page');
    }
    
    // Monitor modal opening
    const bookAppointmentModal = document.getElementById('bookAppointmentModal');
    if (bookAppointmentModal) {
        logDebug('Book appointment modal found');
        
        bookAppointmentModal.addEventListener('show.bs.modal', () => {
            logDebug('Modal opening');
            setTimeout(captureModalState, 50);
        });
        
        bookAppointmentModal.addEventListener('shown.bs.modal', () => {
            logDebug('Modal opened');
            setTimeout(captureModalState, 500);
        });
    } else {
        logDebug('Book appointment modal not found');
    }
}

// Capture the state of the modal
function captureModalState() {
    const doctorSelect = document.getElementById('doctor_id');
    
    if (doctorSelect) {
        const availableDoctors = window.doctorData || [];
        
        logDebug('Modal state captured', {
            doctorSelect: {
                optionsCount: doctorSelect.options.length,
                options: Array.from(doctorSelect.options).map(o => ({
                    value: o.value,
                    text: o.text,
                    disabled: o.disabled
                }))
            },
            availableDoctors
        });
    }
}

// Function to manually load doctors into select
function loadDoctorsManually(doctorsList) {
    logDebug('Manually loading doctors', { doctorCount: doctorsList.length, doctors: doctorsList });
    
    const doctorSelect = document.getElementById('doctor_id');
    if (!doctorSelect) {
        logDebug('Cannot load doctors - select element not found');
        return false;
    }
    
    // Clear existing options except first placeholder
    while (doctorSelect.options.length > 1) {
        doctorSelect.remove(1);
    }
    
    // Add each doctor
    doctorsList.forEach(doctor => {
        const option = document.createElement('option');
        option.value = doctor.id;
        option.textContent = `Dr. ${doctor.firstName} ${doctor.lastName}`;
        doctorSelect.appendChild(option);
    });
    
    logDebug('Doctors loaded manually', { 
        newOptionCount: doctorSelect.options.length,
        success: doctorSelect.options.length > 1
    });
    
    return doctorSelect.options.length > 1;
}

// Initialize when the DOM is fully loaded
document.addEventListener('DOMContentLoaded', () => {
    initializeDebugger();
    
    // Check if we have a 'book now' button that opens the modal
    const bookButtons = document.querySelectorAll('[data-bs-target="#bookAppointmentModal"]');
    logDebug('Book buttons found', { count: bookButtons.length });
});

// Export functions for global use
window.AppointmentDebugger = {
    logs: debugLogs,
    logDebug: logDebug,
    loadDoctorsManually: loadDoctorsManually
};

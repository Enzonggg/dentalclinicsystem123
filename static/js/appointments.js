/**
 * Appointments functionality for Dental Clinic System
 */

// Store loaded doctors for reuse
let loadedDoctors = [];

/**
 * Load doctors into a select dropdown
 * @param {HTMLSelectElement} selectElement - The select element to populate
 */
function loadDoctorsForSelect(selectElement) {
    console.log('Loading doctors for select element...');
    
    // If we already have window.doctorData, use it directly (fastest)
    if (window.doctorData && window.doctorData.length > 0) {
        console.log('Using window.doctorData:', window.doctorData);
        populateSelectWithDoctors(selectElement, window.doctorData);
        return;
    }
    
    // Already populated?
    if (selectElement.options.length > 1) {
        console.log('Select already has options, skipping load');
        return;
    }
    
    // Show loading state
    const loadingOption = document.createElement('option');
    loadingOption.textContent = 'Loading doctors...';
    loadingOption.disabled = true;
    selectElement.appendChild(loadingOption);
    
    // Try fetching from API
    fetch('/api/doctors')
        .then(response => {
            if (!response.ok) throw new Error(`Server returned ${response.status}`);
            return response.json();
        })
        .then(data => {
            // Remove loading option
            while (selectElement.options.length > 1) {
                selectElement.remove(1);
            }
            
            // Add doctor options
            if (data.doctors && data.doctors.length > 0) {
                console.log('Doctors loaded from API:', data.doctors);
                loadedDoctors = data.doctors;
                populateSelectWithDoctors(selectElement, data.doctors);
                
                // Update status message if it exists
                const statusElement = document.getElementById('doctorLoadingStatus');
                if (statusElement) {
                    statusElement.textContent = `${data.doctors.length} doctor(s) loaded successfully`;
                    statusElement.className = 'form-text text-success';
                }
            } else {
                throw new Error('No doctors returned from API');
            }
        })
        .catch(error => {
            console.error('Error fetching doctors:', error);
            
            // Remove loading option
            while (selectElement.options.length > 1) {
                selectElement.remove(1);
            }
            
            // Add error option
            const errorOption = document.createElement('option');
            errorOption.textContent = 'Error loading doctors';
            errorOption.disabled = true;
            selectElement.appendChild(errorOption);
            
            // Update status message if it exists
            const statusElement = document.getElementById('doctorLoadingStatus');
            if (statusElement) {
                statusElement.textContent = 'Error loading doctors. Please refresh the page or contact support.';
                statusElement.className = 'form-text text-danger';
            }
        });
}

/**
 * Populate a select element with doctor options
 * @param {HTMLSelectElement} selectElement - The select element to populate
 * @param {Array} doctors - Array of doctor objects
 */
function populateSelectWithDoctors(selectElement, doctors) {
    // First, clear existing options after the placeholder
    while (selectElement.options.length > 1) {
        selectElement.remove(1);
    }
    
    doctors.forEach(doctor => {
        const option = document.createElement('option');
        option.value = doctor.id;
        
        // Handle different doctor data formats
        if (doctor.firstName && doctor.lastName) {
            option.textContent = `Dr. ${doctor.firstName} ${doctor.lastName}`;
        } else if (doctor.first_name && doctor.last_name) {
            option.textContent = `Dr. ${doctor.first_name} ${doctor.last_name}`;
        } else {
            option.textContent = `Doctor #${doctor.id}`;
        }
        
        selectElement.appendChild(option);
    });
}

// Initialize when the DOM is fully loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded - initializing appointments.js');
    
    // Check for the appointment modal
    const modal = document.getElementById('bookAppointmentModal');
    if (modal) {
        // Load doctors when modal is shown
        modal.addEventListener('show.bs.modal', function() {
            const doctorSelect = document.getElementById('doctor_id');
            if (doctorSelect) {
                console.log('Modal opening, loading doctors');
                loadDoctorsForSelect(doctorSelect);
            }
        });
    }
    
    // Immediate check for doctor select (in case modal is already open)
    const doctorSelect = document.getElementById('doctor_id');
    if (doctorSelect) {
        // If the select has only the placeholder option, try to load doctors
        if (doctorSelect.options.length <= 1) {
            console.log('Immediate load of doctors for select');
            loadDoctorsForSelect(doctorSelect);
        }
    }
});

// Export functions for global use
window.AppointmentManager = {
    loadDoctorsForSelect: loadDoctorsForSelect,
    populateSelectWithDoctors: populateSelectWithDoctors
};

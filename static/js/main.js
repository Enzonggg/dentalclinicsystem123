document.addEventListener('DOMContentLoaded', function() {
    // Toggle sidebar
    const toggleButton = document.getElementById('menu-toggle');
    if (toggleButton) {
        toggleButton.addEventListener('click', function() {
            document.getElementById('wrapper').classList.toggle('toggled');
        });
    }

    // Form validation for registration
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', function(event) {
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirm_password').value;
            
            if (password !== confirmPassword) {
                event.preventDefault();
                showAlert('Passwords do not match!', 'error');
                return false;
            }
            
            return true;
        });
    }

    // Live username check
    const usernameInput = document.getElementById('username');
    if (usernameInput && document.getElementById('registerForm')) {
        usernameInput.addEventListener('blur', function() {
            const username = this.value;
            if (username.length < 4) return;
            
            fetch('/api/check-username', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ username: username }),
            })
            .then(response => response.json())
            .then(data => {
                if (data.exists) {
                    showAlert('Username already exists!', 'error', 'usernameError');
                } else {
                    hideAlert('usernameError');
                }
            });
        });
    }

    // Live email check
    const emailInput = document.getElementById('email');
    if (emailInput && document.getElementById('registerForm')) {
        emailInput.addEventListener('blur', function() {
            const email = this.value;
            if (!email.includes('@')) return;
            
            fetch('/api/check-email', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ email: email }),
            })
            .then(response => response.json())
            .then(data => {
                if (data.exists) {
                    showAlert('Email already exists!', 'error', 'emailError');
                } else {
                    hideAlert('emailError');
                }
            });
        });
    }

    // Patient appointment booking date validation
    const dateInput = document.getElementById('date');
    if (dateInput) {
        const now = new Date();
        now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
        
        // Set the min attribute to current date and time
        dateInput.min = now.toISOString().slice(0, 16);
        
        // Set the max attribute to 3 months from now
        const maxDate = new Date();
        maxDate.setMonth(maxDate.getMonth() + 3);
        maxDate.setMinutes(maxDate.getMinutes() - maxDate.getTimezoneOffset());
        dateInput.max = maxDate.toISOString().slice(0, 16);
    }

    // Patient appointment cancellation confirmation
    const cancelAppointmentButtons = document.querySelectorAll('.cancel-appointment-btn');
    cancelAppointmentButtons.forEach(button => {
        button.addEventListener('click', function(event) {
            if (!confirm('Are you sure you want to cancel this appointment?')) {
                event.preventDefault();
            }
        });
    });

    // Doctor appointment status update
    const updateStatusButtons = document.querySelectorAll('.update-status-btn');
    updateStatusButtons.forEach(button => {
        button.addEventListener('click', function() {
            const appointmentId = this.getAttribute('data-appointment-id');
            const status = this.getAttribute('data-status');
            
            fetch(`/api/appointments/${appointmentId}/status`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ status: status }),
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showAlert('Appointment status updated successfully!', 'success');
                    setTimeout(() => {
                        window.location.reload();
                    }, 1500);
                } else {
                    showAlert('Failed to update appointment status.', 'error');
                }
            });
        });
    });

    // Notification system
    const notificationBell = document.getElementById('notificationBell');
    const notificationDropdown = document.getElementById('notificationDropdown');
    
    if (notificationBell) {
        // Check for notifications every 30 seconds
        fetchNotifications();
        setInterval(fetchNotifications, 30000);
        
        // Mark notification as read when clicked
        notificationDropdown.addEventListener('click', function(event) {
            const target = event.target.closest('.notification-item');
            if (target) {
                const notificationId = target.getAttribute('data-notification-id');
                
                fetch('/api/notifications/mark-read', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ notification_id: notificationId }),
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        target.classList.add('read');
                        updateNotificationCount();
                    }
                });
            }
        });
    }

    // Patient search functionality for receptionists and doctors
    const patientSearchInput = document.getElementById('patientSearch');
    if (patientSearchInput) {
        patientSearchInput.addEventListener('input', debounce(function() {
            const query = this.value;
            
            if (query.length < 2) {
                document.getElementById('searchResults').innerHTML = '';
                return;
            }
            
            fetch(`/search/patients?q=${encodeURIComponent(query)}`)
                .then(response => response.json())
                .then(data => {
                    const resultsContainer = document.getElementById('searchResults');
                    resultsContainer.innerHTML = '';
                    
                    data.forEach(patient => {
                        const resultItem = document.createElement('div');
                        resultItem.className = 'search-result-item';
                        resultItem.innerHTML = `
                            <div>${patient.name}</div>
                            <div class="text-muted">${patient.email}</div>
                        `;
                        resultItem.addEventListener('click', function() {
                            window.location.href = `/doctor/medical_records/${patient.id}`;
                        });
                        
                        resultsContainer.appendChild(resultItem);
                    });
                });
        }, 300));
    }

    // Session management and validation
    const isLoginPage = window.location.pathname.includes('/login');
    const isRegisterPage = window.location.pathname.includes('/register');
    
    // Don't run session checks on login or register pages
    if (isLoginPage || isRegisterPage) {
        setupLoginForm();
        return;
    }
    
    // For other pages, check for session status
    checkSessionStatus();
    
    // Setup navigation event listeners
    setupNavigation();
});

function checkSessionStatus() {
    // This function could make an AJAX call to verify session is still valid
    // For simplicity, we'll just check for session timeout notifications
    
    // Look for session timeout messages
    const flashMessages = document.querySelectorAll('.alert');
    flashMessages.forEach(message => {
        const messageText = message.textContent.toLowerCase();
        if (messageText.includes('session') && 
            (messageText.includes('expired') || messageText.includes('invalid'))) {
            console.warn('Session issue detected:', messageText);
            
            // Add a redirect after a delay if we're not already on the login page
            if (!window.location.pathname.includes('/login')) {
                setTimeout(() => {
                    window.location.href = '/login';
                }, 3000);
            }
        }
    });
}

function setupLoginForm() {
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', function(e) {
            const username = document.getElementById('username').value.trim();
            const password = document.getElementById('password').value;
            
            if (!username || !password) {
                e.preventDefault();
                showError('Please enter both usern`ame and password.');
                return false;
            }
            
            // Log that a login attempt is being made (for debugging)
            console.log('Login attempt for:', username);
            
            // Clear any previous errors
            clearErrors();
            
            // Let the form submit normally
            return true;
        });
    }
    
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', function(e) {
            const username = document.getElementById('username').value.trim();
            const email = document.getElementById('email').value.trim();
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirm_password').value;
            
            // Validate form
            if (!username || !email || !password || !confirmPassword) {
                e.preventDefault();
                showError('Please fill out all required fields.');
                return false;
            }
            
            if (password !== confirmPassword) {
                e.preventDefault();
                showError('Passwords do not match.');
                return false;
            }
            
            // Clear any previous errors
            clearErrors();
            
            // Let the form submit normally
            return true;
        });
    }
}

function setupNavigation() {
    // Add event listener to log out link/button
    const logoutLinks = document.querySelectorAll('a[href*="logout"]');
    logoutLinks.forEach(link => {
        link.addEventListener('click', function() {
            console.log('User logging out');
            // Could add additional cleanup here if needed
        });
    });
}

function showError(message) {
    // Find or create error container
    let errorContainer = document.getElementById('loginError');
    if (!errorContainer) {
        errorContainer = document.createElement('div');
        errorContainer.id = 'loginError';
        errorContainer.className = 'alert alert-danger mt-3';
        
        // Find the form and insert error before it
        const form = document.querySelector('form');
        if (form) {
            form.parentNode.insertBefore(errorContainer, form);
        }
    }
    
    errorContainer.textContent = message;
    errorContainer.style.display = 'block';
}

function clearErrors() {
    const errorContainer = document.getElementById('loginError');
    if (errorContainer) {
        errorContainer.style.display = 'none';
    }
}

// Check for username/email availability on registration form
document.addEventListener('DOMContentLoaded', function() {
    const usernameField = document.getElementById('username');
    const emailField = document.getElementById('email');
    
    if (usernameField) {
        usernameField.addEventListener('blur', function() {
            if (usernameField.value.trim()) {
                checkUsername(usernameField.value);
            }
        });
    }
    
    if (emailField) {
        emailField.addEventListener('blur', function() {
            if (emailField.value.trim()) {
                checkEmail(emailField.value);
            }
        });
    }
});

function checkUsername(username) {
    const usernameError = document.getElementById('usernameError');
    if (!usernameError) return;
    
    fetch('/api/check-username', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username: username }),
    })
    .then(response => response.json())
    .then(data => {
        if (data.exists) {
            usernameError.textContent = 'Username already exists';
            usernameError.className = 'text-danger small';
        } else {
            usernameError.textContent = 'Username available';
            usernameError.className = 'text-success small';
        }
    })
    .catch(error => {
        console.error('Error checking username:', error);
    });
}

function checkEmail(email) {
    const emailError = document.getElementById('emailError');
    if (!emailError) return;
    
    fetch('/api/check-email', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email: email }),
    })
    .then(response => response.json())
    .then(data => {
        if (data.exists) {
            emailError.textContent = 'Email already exists';
            emailError.className = 'text-danger small';
        } else {
            emailError.textContent = 'Email available';
            emailError.className = 'text-success small';
        }
    })
    .catch(error => {
        console.error('Error checking email:', error);
    });
}

// Helper functions
function fetchNotifications() {
    fetch('/api/notifications')
        .then(response => response.json())
        .then(data => {
            updateNotificationUI(data);
        });
}

function updateNotificationUI(notifications) {
    const notificationList = document.getElementById('notificationList');
    const notificationCount = document.getElementById('notificationCount');
    
    if (notifications.length > 0) {
        notificationCount.textContent = notifications.length;
        notificationCount.classList.remove('d-none');
        
        notificationList.innerHTML = '';
        notifications.forEach(notification => {
            const notificationItem = document.createElement('a');
            notificationItem.className = `dropdown-item notification-item notification-${notification.type}`;
            notificationItem.setAttribute('data-notification-id', notification.id);
            notificationItem.href = '#';
            
            notificationItem.innerHTML = `
                <div class="notification-title">${notification.title}</div>
                <div class="notification-message">${notification.message}</div>
                <div class="notification-time">${notification.created_at}</div>
            `;
            
            notificationList.appendChild(notificationItem);
        });
    } else {
        notificationCount.classList.add('d-none');
        notificationList.innerHTML = '<div class="dropdown-item text-center">No new notifications</div>';
    }
}

function updateNotificationCount() {
    const notificationItems = document.querySelectorAll('.notification-item:not(.read)');
    const notificationCount = document.getElementById('notificationCount');
    
    if (notificationItems.length > 0) {
        notificationCount.textContent = notificationItems.length;
        notificationCount.classList.remove('d-none');
    } else {
        notificationCount.classList.add('d-none');
    }
}

function showAlert(message, type, containerId = 'alertContainer') {
    let container = document.getElementById(containerId);
    
    if (!container) {
        container = document.createElement('div');
        container.id = containerId;
        container.className = 'alert-container';
        document.body.appendChild(container);
    }
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    container.appendChild(alert);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        alert.classList.remove('show');
        setTimeout(() => {
            container.removeChild(alert);
        }, 150);
    }, 5000);
}

function hideAlert(containerId) {
    const container = document.getElementById(containerId);
    if (container) {
        container.innerHTML = '';
    }
}

function debounce(func, wait) {
    let timeout;
    return function() {
        const context = this;
        const args = arguments;
        clearTimeout(timeout);
        timeout = setTimeout(() => {
            func.apply(context, args);
        }, wait);
    };
}

// Initialize delete user modals
document.addEventListener('DOMContentLoaded', function() {
    // Check if we're on the admin users page
    if (document.querySelector('.dropdown-item.text-danger[data-bs-target^="#deleteUserModal"]')) {
        console.log('Delete user buttons found and initialized');
        
        // Make sure Bootstrap JS is loaded
        if (typeof bootstrap !== 'undefined') {
            // Log available modals
            document.querySelectorAll('.modal').forEach(modal => {
                console.log('Modal found:', modal.id);
            });
        } else {
            console.error('Bootstrap JS is not loaded properly!');
        }
    }
});

// Image preview functionality for profile picture upload
document.addEventListener('DOMContentLoaded', function() {
    const profilePictureInput = document.getElementById('profile_picture');
    const imagePreview = document.getElementById('imagePreview');
    const previewImg = document.getElementById('preview');
    
    if (profilePictureInput) {
        profilePictureInput.addEventListener('change', function() {
            if (this.files && this.files[0]) {
                const file = this.files[0];
                
                // Check if file is an image
                if (!file.type.match('image.*')) {
                    alert('Please select an image file');
                    this.value = '';
                    imagePreview.style.display = 'none';
                    return;
                }
                
                // Check file size (max 5MB)
                if (file.size > 5 * 1024 * 1024) {
                    alert('File size exceeds 5MB. Please select a smaller image.');
                    this.value = '';
                    imagePreview.style.display = 'none';
                    return;
                }
                
                const reader = new FileReader();
                
                reader.onload = function(e) {
                    previewImg.src = e.target.result;
                    imagePreview.style.display = 'block';
                }
                
                reader.readAsDataURL(file);
            } else {
                imagePreview.style.display = 'none';
            }
        });
    }
});

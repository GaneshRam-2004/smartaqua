// alerts.js - Handles alert management functionality

// Initialize alert page when DOM content is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Setup alert action buttons
    setupAlertActions();
    
    // Periodically refresh alerts in the background
    setInterval(refreshAlerts, 30000); // Every 30 seconds
});

// Set up event handlers for alert actions
function setupAlertActions() {
    // Setup resolve buttons
    document.querySelectorAll('.resolve-alert-btn').forEach(button => {
        button.addEventListener('click', function() {
            const alertId = this.getAttribute('data-alert-id');
            resolveAlert(alertId);
        });
    });
}

// Resolve an alert via the API
function resolveAlert(alertId) {
    fetch(`/api/alerts/resolve/${alertId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Remove alert from active list and add to resolved list
            const alertElement = document.getElementById(`alert-${alertId}`);
            if (alertElement) {
                // Optional: animate the alert removal
                alertElement.classList.add('alert-resolving');
                
                // Remove after animation completes
                setTimeout(() => {
                    alertElement.remove();
                    
                    // Check if there are no more active alerts
                    const activeAlertsContainer = document.getElementById('active-alerts');
                    if (activeAlertsContainer && activeAlertsContainer.children.length === 0) {
                        activeAlertsContainer.innerHTML = '<div class="alert alert-success">No active alerts</div>';
                    }
                    
                    // Refresh the resolved alerts section
                    refreshResolvedAlerts();
                }, 500);
            }
        }
    })
    .catch(error => {
        console.error('Error resolving alert:', error);
    });
}

// Refresh the alerts page without reloading
function refreshAlerts() {
    // In a full implementation, this would use an API endpoint
    // to fetch the latest alerts and update the DOM
    
    // For demonstration, we'll just reload the page if there are active alerts
    const activeAlertsContainer = document.getElementById('active-alerts');
    if (activeAlertsContainer && activeAlertsContainer.querySelector('.alert-danger')) {
        location.reload();
    }
}

// Refresh just the resolved alerts section
function refreshResolvedAlerts() {
    // In a full implementation, this would use an API endpoint
    // For demonstration, we'll just reload the page
    location.reload();
}

// Create a new alert notification
function createAlertNotification(alertData) {
    // Create and show a toast notification for new alerts
    const toastContainer = document.getElementById('toast-container');
    if (!toastContainer) return;
    
    const toastId = `toast-${Date.now()}`;
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');
    toast.setAttribute('id', toastId);
    
    toast.innerHTML = `
        <div class="toast-header bg-danger text-white">
            <strong class="me-auto">Aquarium Alert</strong>
            <small>${new Date().toLocaleTimeString()}</small>
            <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
        </div>
        <div class="toast-body">
            ${alertData.message}
        </div>
    `;
    
    toastContainer.appendChild(toast);
    
    // Initialize and show the toast
    const toastInstance = new bootstrap.Toast(toast);
    toastInstance.show();
}

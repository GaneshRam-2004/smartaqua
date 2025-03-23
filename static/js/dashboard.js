// dashboard.js - Handles real-time updates and interactions on the dashboard

// Cache DOM elements
const refreshInterval = 5000; // Update interval in milliseconds
let chartInstances = {}; // Store chart instances for updates

// Initialize dashboard when page loads
document.addEventListener('DOMContentLoaded', function() {
    // Initialize gauges and charts
    initializeGauges();
    initializeCharts();
    
    // Setup refresh timers
    setupRefreshTimers();
    
    // Setup simulation button (for development)
    setupSimulationButton();
});

// Setup timers to refresh data
function setupRefreshTimers() {
    // Initial data load
    refreshSensorData();
    
    // Set interval for periodic updates
    setInterval(refreshSensorData, refreshInterval);
}

// Fetch latest sensor data from API
function refreshSensorData() {
    fetch('/api/readings/latest')
        .then(response => response.json())
        .then(data => {
            updateDashboardValues(data);
            updateGauges(data);
            updateMiniCharts(data);
        })
        .catch(error => {
            console.error('Error fetching sensor data:', error);
        });
}

// Update displayed values on dashboard
function updateDashboardValues(data) {
    // Update timestamp
    const timestamp = new Date(data.timestamp);
    document.getElementById('last-updated').textContent = 
        `Last updated: ${timestamp.toLocaleTimeString()}`;
    
    // Update each sensor value
    for (const [key, value] of Object.entries(data)) {
        if (key === 'timestamp' || key === 'id') continue;
        
        const valueElement = document.getElementById(`${key}-value`);
        if (valueElement) {
            valueElement.textContent = value !== null ? value.toFixed(2) : 'N/A';
            
            // Check thresholds and update styling
            updateParameterStatus(key, value);
        }
    }
}

// Update status indicators based on threshold values
function updateParameterStatus(parameter, value) {
    const statusElement = document.getElementById(`${parameter}-status`);
    if (!statusElement) return;
    
    // Get threshold values from data attributes
    const card = document.getElementById(`${parameter}-card`);
    if (!card) return;
    
    const minValue = parseFloat(card.dataset.min);
    const maxValue = parseFloat(card.dataset.max);
    
    // Clear previous status classes
    statusElement.classList.remove('text-success', 'text-warning', 'text-danger');
    card.classList.remove('border-success', 'border-warning', 'border-danger');
    
    // Apply appropriate status
    if (
        (minValue && value < minValue) || 
        (maxValue && value > maxValue)
    ) {
        // Critical - outside thresholds
        statusElement.classList.add('text-danger');
        statusElement.innerHTML = '<i class="fas fa-exclamation-triangle"></i> Critical';
        card.classList.add('border-danger');
    } else if (
        (minValue && value < minValue + (maxValue - minValue) * 0.1) || 
        (maxValue && value > maxValue - (maxValue - minValue) * 0.1)
    ) {
        // Warning - near thresholds
        statusElement.classList.add('text-warning');
        statusElement.innerHTML = '<i class="fas fa-exclamation-circle"></i> Warning';
        card.classList.add('border-warning');
    } else {
        // Normal
        statusElement.classList.add('text-success');
        statusElement.innerHTML = '<i class="fas fa-check-circle"></i> Normal';
        card.classList.add('border-success');
    }
}

// Initialize gauge charts
function initializeGauges() {
    // This would create gauge visualizations for critical parameters
    // For simplicity, we'll use Chart.js for all visualizations
}

// Initialize mini-charts on dashboard
function initializeCharts() {
    const parameters = [
        'ph', 'water_temp', 'dissolved_oxygen', 'ammonia_level'
    ];
    
    parameters.forEach(param => {
        const ctx = document.getElementById(`${param}-chart`);
        if (!ctx) return;
        
        // Fetch recent history for this parameter
        fetch(`/api/readings/history?parameter=${param}&hours=6`)
            .then(response => response.json())
            .then(data => {
                // Create chart
                const chart = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: data.labels,
                        datasets: [{
                            label: param,
                            data: data.values,
                            borderColor: getParameterColor(param),
                            tension: 0.2,
                            fill: false
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: {
                            x: {
                                display: false
                            },
                            y: {
                                display: false
                            }
                        },
                        plugins: {
                            legend: {
                                display: false
                            },
                            tooltip: {
                                enabled: true
                            }
                        },
                        elements: {
                            point: {
                                radius: 0
                            }
                        }
                    }
                });
                
                // Store chart instance for updates
                chartInstances[param] = chart;
            })
            .catch(error => {
                console.error(`Error fetching ${param} history:`, error);
            });
    });
}

// Update mini charts with latest data
function updateMiniCharts(latestData) {
    // In a full implementation, we would update each chart with latest data point
    // For this demo, we'll just refresh the whole chart every minute
    
    const now = new Date();
    if (now.getSeconds() === 0) {
        Object.keys(chartInstances).forEach(param => {
            fetch(`/api/readings/history?parameter=${param}&hours=6`)
                .then(response => response.json())
                .then(data => {
                    chartInstances[param].data.labels = data.labels;
                    chartInstances[param].data.datasets[0].data = data.values;
                    chartInstances[param].update();
                })
                .catch(error => {
                    console.error(`Error updating ${param} chart:`, error);
                });
        });
    }
}

// Get color for parameter visualization
function getParameterColor(parameter) {
    const colors = {
        'ph': '#8884d8',
        'turbidity': '#82ca9d',
        'dissolved_oxygen': '#8dd1e1',
        'water_temp': '#a4de6c',
        'air_temp': '#d0ed57',
        'humidity': '#ffc658',
        'co2_level': '#ff8042',
        'ammonia_level': '#ff6b6b'
    };
    
    return colors[parameter] || '#666666';
}

// Setup simulation button for development
function setupSimulationButton() {
    const simulateButton = document.getElementById('simulate-data');
    if (simulateButton) {
        simulateButton.addEventListener('click', function() {
            fetch('/api/simulate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    refreshSensorData();
                }
            })
            .catch(error => {
                console.error('Error simulating data:', error);
            });
        });
    }
}

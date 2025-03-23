// charts.js - Handles historical data visualization

// Store chart instances to update them
let historyChart = null;

// Initialize charts when history page loads
document.addEventListener('DOMContentLoaded', function() {
    // Check if we're on the history page
    if (document.getElementById('history-chart')) {
        initializeHistoryControls();
        loadHistoricalData();
    }
});

// Set up history page controls
function initializeHistoryControls() {
    // Set up parameter selector
    const parameterSelect = document.getElementById('parameter-select');
    if (parameterSelect) {
        parameterSelect.addEventListener('change', loadHistoricalData);
    }
    
    // Set up time period selector
    const periodSelect = document.getElementById('period-select');
    if (periodSelect) {
        periodSelect.addEventListener('change', loadHistoricalData);
    }
}

// Load historical data based on selected parameter and period
function loadHistoricalData() {
    const parameter = document.getElementById('parameter-select').value;
    const hours = document.getElementById('period-select').value;
    
    fetch(`/api/readings/history?parameter=${parameter}&hours=${hours}`)
        .then(response => response.json())
        .then(data => {
            renderHistoryChart(data);
        })
        .catch(error => {
            console.error('Error loading historical data:', error);
        });
}

// Render or update the history chart
function renderHistoryChart(data) {
    const ctx = document.getElementById('history-chart');
    if (!ctx) return;
    
    // Set up chart configuration
    const config = {
        type: 'line',
        data: {
            labels: data.labels,
            datasets: [{
                label: getParameterLabel(data.parameter),
                data: data.values,
                borderColor: getParameterColor(data.parameter),
                backgroundColor: getParameterColor(data.parameter, 0.1),
                borderWidth: 2,
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Time'
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: getParameterUnits(data.parameter)
                    }
                }
            },
            plugins: {
                tooltip: {
                    mode: 'index',
                    intersect: false
                },
                legend: {
                    position: 'top',
                }
            }
        }
    };
    
    // Create or update chart
    if (historyChart) {
        historyChart.data = config.data;
        historyChart.options = config.options;
        historyChart.update();
    } else {
        historyChart = new Chart(ctx, config);
    }
    
    // Update parameter title
    const chartTitle = document.getElementById('chart-title');
    if (chartTitle) {
        chartTitle.textContent = `${getParameterLabel(data.parameter)} History`;
    }
    
    // Update y-axis label
    historyChart.options.scales.y.title.text = getParameterUnits(data.parameter);
    historyChart.update();
}

// Get human-readable parameter label
function getParameterLabel(parameter) {
    const labels = {
        'ph': 'pH Level',
        'turbidity': 'Turbidity',
        'dissolved_oxygen': 'Dissolved Oxygen',
        'water_temp': 'Water Temperature',
        'air_temp': 'Air Temperature',
        'humidity': 'Humidity',
        'co2_level': 'CO2 Level',
        'ammonia_level': 'Ammonia Level'
    };
    
    return labels[parameter] || parameter;
}

// Get appropriate units for parameter
function getParameterUnits(parameter) {
    const units = {
        'ph': 'pH',
        'turbidity': 'NTU',
        'dissolved_oxygen': 'mg/L',
        'water_temp': '°C',
        'air_temp': '°C',
        'humidity': '%',
        'co2_level': 'ppm',
        'ammonia_level': 'ppm'
    };
    
    return units[parameter] || '';
}

// Get color for parameter (with optional opacity)
function getParameterColor(parameter, alpha = 1) {
    const colors = {
        'ph': `rgba(136, 132, 216, ${alpha})`,
        'turbidity': `rgba(130, 202, 157, ${alpha})`,
        'dissolved_oxygen': `rgba(141, 209, 225, ${alpha})`,
        'water_temp': `rgba(164, 222, 108, ${alpha})`,
        'air_temp': `rgba(208, 237, 87, ${alpha})`,
        'humidity': `rgba(255, 198, 88, ${alpha})`,
        'co2_level': `rgba(255, 128, 66, ${alpha})`,
        'ammonia_level': `rgba(255, 107, 107, ${alpha})`
    };
    
    return colors[parameter] || `rgba(102, 102, 102, ${alpha})`;
}

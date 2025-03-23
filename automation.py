import logging
from datetime import datetime
from models import AlertThreshold, Alert, AutomationAction, db

logger = logging.getLogger(__name__)

def check_thresholds(reading):
    """
    Check if a sensor reading exceeds any configured thresholds.
    
    Args:
        reading: A SensorReading object to check
        
    Returns:
        List of created Alert objects, if any
    """
    # Get all configured thresholds
    thresholds = AlertThreshold.query.all()
    created_alerts = []
    
    # Map of parameter names to display names for alert messages
    parameter_names = {
        'ph': 'pH',
        'turbidity': 'Turbidity',
        'dissolved_oxygen': 'Dissolved Oxygen',
        'water_temp': 'Water Temperature',
        'air_temp': 'Air Temperature',
        'humidity': 'Humidity',
        'co2_level': 'CO2 Level',
        'ammonia_level': 'Ammonia Level'
    }
    
    # Map of units for each parameter
    parameter_units = {
        'ph': '',
        'turbidity': 'NTU',
        'dissolved_oxygen': 'mg/L',
        'water_temp': '°C',
        'air_temp': '°C',
        'humidity': '%',
        'co2_level': 'ppm',
        'ammonia_level': 'ppm'
    }
    
    # Check each threshold
    for threshold in thresholds:
        # Skip if alerts are disabled for this parameter
        if not threshold.alert_enabled:
            continue
        
        parameter = threshold.parameter
        value = getattr(reading, parameter)
        
        # Skip if the reading doesn't have this parameter
        if value is None:
            continue
        
        # Check minimum threshold
        if threshold.min_value is not None and value < threshold.min_value:
            message = f"{parameter_names[parameter]} is too low: {value:.2f} {parameter_units[parameter]} (below {threshold.min_value:.2f})"
            alert = Alert(
                parameter=parameter,
                value=value,
                message=message
            )
            db.session.add(alert)
            created_alerts.append(alert)
            logger.warning(message)
        
        # Check maximum threshold
        elif threshold.max_value is not None and value > threshold.max_value:
            message = f"{parameter_names[parameter]} is too high: {value:.2f} {parameter_units[parameter]} (above {threshold.max_value:.2f})"
            alert = Alert(
                parameter=parameter,
                value=value,
                message=message
            )
            db.session.add(alert)
            created_alerts.append(alert)
            logger.warning(message)
    
    # Save alerts to database
    if created_alerts:
        db.session.commit()
    
    return created_alerts

def perform_corrective_action(alert):
    """
    Perform an automated corrective action based on an alert.
    
    Args:
        alert: The Alert object that triggered the action
        
    Returns:
        AutomationAction object if an action was taken, None otherwise
    """
    # Check if automatic correction is enabled for this parameter
    threshold = AlertThreshold.query.filter_by(parameter=alert.parameter).first()
    
    if not threshold or not threshold.auto_correct:
        return None
    
    action_taken = None
    
    # Determine appropriate action based on parameter
    if alert.parameter == 'ph':
        if alert.value < threshold.min_value:
            action_taken = "Activated pH increaser pump"
        else:
            action_taken = "Activated pH decreaser pump"
    
    elif alert.parameter == 'water_temp':
        if alert.value < threshold.min_value:
            action_taken = "Activated water heater"
        else:
            action_taken = "Activated water cooler"
    
    elif alert.parameter == 'dissolved_oxygen':
        if alert.value < threshold.min_value:
            action_taken = "Increased air pump intensity"
    
    elif alert.parameter == 'turbidity':
        if alert.value > threshold.max_value:
            action_taken = "Activated water filter"
    
    elif alert.parameter == 'ammonia_level':
        if alert.value > threshold.max_value:
            action_taken = "Initiated partial water change"
    
    # Record the action if one was taken
    if action_taken:
        automation = AutomationAction(
            parameter=alert.parameter,
            value_before=alert.value,
            action_taken=action_taken
        )
        db.session.add(automation)
        db.session.commit()
        
        logger.info(f"Automated action: {action_taken}")
        return automation
    
    return None

def execute_command(command, params=None):
    """
    In a real implementation, this function would send commands to the ESP32
    or other hardware to perform physical actions.
    
    For this simulation, we just log the command.
    """
    logger.info(f"Would execute command: {command} with parameters: {params}")
    return True

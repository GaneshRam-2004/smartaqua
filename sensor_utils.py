import random
from datetime import datetime, timedelta
from models import SensorReading, db

def get_latest_readings():
    """
    Get the most recent sensor readings from the database.
    Returns a dictionary of sensor values or default values if no readings exist.
    """
    latest = SensorReading.query.order_by(SensorReading.timestamp.desc()).first()
    
    if not latest:
        # Return default values if no readings exist
        return {
            'timestamp': datetime.utcnow().isoformat(),
            'ph': 7.0,
            'turbidity': 5.0,
            'dissolved_oxygen': 8.0,
            'water_temp': 24.0,
            'air_temp': 22.0,
            'humidity': 55.0,
            'co2_level': 400.0,
            'ammonia_level': 0.1
        }
    
    return latest.to_dict()

def simulate_sensor_data():
    """
    Generate simulated sensor data for testing and development purposes.
    Returns a dictionary of simulated sensor values.
    
    In a real implementation, this would be replaced with actual sensor
    readings from ESP32 or other hardware.
    """
    # Get the latest reading to base our simulation on
    latest = SensorReading.query.order_by(SensorReading.timestamp.desc()).first()
    
    if latest:
        # Slightly vary the last values to simulate real-time changes
        base_ph = latest.ph if latest.ph else 7.0
        base_turbidity = latest.turbidity if latest.turbidity else 5.0
        base_oxygen = latest.dissolved_oxygen if latest.dissolved_oxygen else 8.0
        base_water_temp = latest.water_temp if latest.water_temp else 24.0
        base_air_temp = latest.air_temp if latest.air_temp else 22.0
        base_humidity = latest.humidity if latest.humidity else 55.0
        base_co2 = latest.co2_level if latest.co2_level else 400.0
        base_ammonia = latest.ammonia_level if latest.ammonia_level else 0.1
    else:
        # Default values if no previous readings
        base_ph = 7.0
        base_turbidity = 5.0
        base_oxygen = 8.0
        base_water_temp = 24.0
        base_air_temp = 22.0
        base_humidity = 55.0
        base_co2 = 400.0
        base_ammonia = 0.1
    
    # Generate small random variations
    return {
        'ph': max(0, min(14, base_ph + random.uniform(-0.2, 0.2))),
        'turbidity': max(0, base_turbidity + random.uniform(-0.5, 0.5)),
        'dissolved_oxygen': max(0, base_oxygen + random.uniform(-0.3, 0.3)),
        'water_temp': max(0, base_water_temp + random.uniform(-0.2, 0.2)),
        'air_temp': base_air_temp + random.uniform(-0.2, 0.2),
        'humidity': max(0, min(100, base_humidity + random.uniform(-1.0, 1.0))),
        'co2_level': max(0, base_co2 + random.uniform(-10.0, 10.0)),
        'ammonia_level': max(0, base_ammonia + random.uniform(-0.05, 0.05))
    }

def get_historical_data(parameter, hours=24):
    """
    Get historical data for a specific parameter over the specified time period.
    
    Args:
        parameter: The sensor parameter to retrieve (e.g., 'ph', 'water_temp')
        hours: Number of hours of history to retrieve (default: 24)
        
    Returns:
        Dictionary with timestamps and values for charting
    """
    # Calculate the time boundary
    since = datetime.utcnow() - timedelta(hours=hours)
    
    # Query the database for readings in the time period
    readings = SensorReading.query.filter(
        SensorReading.timestamp >= since
    ).order_by(SensorReading.timestamp).all()
    
    # Extract timestamps and values
    timestamps = [reading.timestamp.strftime('%Y-%m-%d %H:%M:%S') for reading in readings]
    values = [getattr(reading, parameter) for reading in readings]
    
    return {
        'parameter': parameter,
        'timestamps': timestamps,
        'values': values
    }

def connect_to_esp32():
    """
    In a real implementation, this function would establish a connection
    to an ESP32 microcontroller to receive sensor data.
    
    For this simulation, we'll just return a placeholder message.
    """
    return {"status": "simulated", "message": "Using simulated data instead of ESP32 connection"}

from datetime import datetime
from app import db

class SensorReading(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Water quality parameters
    ph = db.Column(db.Float, nullable=True)  # pH level
    turbidity = db.Column(db.Float, nullable=True)  # Water clarity/cloudiness
    dissolved_oxygen = db.Column(db.Float, nullable=True)  # Dissolved oxygen in mg/L
    
    # Temperature & humidity
    water_temp = db.Column(db.Float, nullable=True)  # Water temperature in Celsius
    air_temp = db.Column(db.Float, nullable=True)  # Air temperature in Celsius
    humidity = db.Column(db.Float, nullable=True)  # Air humidity percentage
    
    # Air quality
    co2_level = db.Column(db.Float, nullable=True)  # CO2 level in ppm
    ammonia_level = db.Column(db.Float, nullable=True)  # Ammonia level in ppm

    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'ph': self.ph,
            'turbidity': self.turbidity,
            'dissolved_oxygen': self.dissolved_oxygen,
            'water_temp': self.water_temp,
            'air_temp': self.air_temp,
            'humidity': self.humidity,
            'co2_level': self.co2_level,
            'ammonia_level': self.ammonia_level
        }

class AlertThreshold(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    
    # Parameter name
    parameter = db.Column(db.String(50), nullable=False, unique=True)
    
    # Threshold values
    min_value = db.Column(db.Float, nullable=True)
    max_value = db.Column(db.Float, nullable=True)
    
    # Whether this parameter should trigger alerts
    alert_enabled = db.Column(db.Boolean, default=True)
    
    # Whether automatic corrective actions should be taken
    auto_correct = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'parameter': self.parameter,
            'min_value': self.min_value,
            'max_value': self.max_value,
            'alert_enabled': self.alert_enabled,
            'auto_correct': self.auto_correct
        }

class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    parameter = db.Column(db.String(50), nullable=False)
    value = db.Column(db.Float, nullable=False)
    message = db.Column(db.String(255), nullable=False)
    resolved = db.Column(db.Boolean, default=False)
    resolved_timestamp = db.Column(db.DateTime, nullable=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'parameter': self.parameter,
            'value': self.value,
            'message': self.message,
            'resolved': self.resolved,
            'resolved_timestamp': self.resolved_timestamp.isoformat() if self.resolved_timestamp else None
        }

class AutomationAction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    parameter = db.Column(db.String(50), nullable=False)
    value_before = db.Column(db.Float, nullable=False)
    action_taken = db.Column(db.String(255), nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'parameter': self.parameter,
            'value_before': self.value_before,
            'action_taken': self.action_taken
        }

import json
from datetime import datetime, timedelta
from flask import render_template, request, jsonify, redirect, url_for, flash
from sqlalchemy import desc, func

from app import db
from models import SensorReading, AlertThreshold, Alert, AutomationAction
from sensor_utils import get_latest_readings, simulate_sensor_data
from automation import check_thresholds, perform_corrective_action

def register_routes(app):
    @app.route('/')
    def index():
        """Main landing page"""
        return render_template('index.html')
    
    @app.route('/dashboard')
    def dashboard():
        """Dashboard to display current aquarium status"""
        latest_readings = get_latest_readings()
        thresholds = {t.parameter: t for t in AlertThreshold.query.all()}
        
        # Get recent alerts
        recent_alerts = Alert.query.order_by(desc(Alert.timestamp)).limit(5).all()
        
        # Get recent automation actions
        recent_actions = AutomationAction.query.order_by(
            desc(AutomationAction.timestamp)).limit(5).all()
        
        return render_template(
            'dashboard.html',
            latest_readings=latest_readings,
            thresholds=thresholds,
            recent_alerts=recent_alerts,
            recent_actions=recent_actions
        )
    
    @app.route('/api/readings/latest')
    def api_latest_readings():
        """API endpoint to get the most recent sensor readings"""
        return jsonify(get_latest_readings())
    
    @app.route('/api/readings/history')
    def api_readings_history():
        """API endpoint to get historical sensor data"""
        parameter = request.args.get('parameter', 'water_temp')
        hours = int(request.args.get('hours', 24))
        
        # Get readings from the last specified hours
        since = datetime.utcnow() - timedelta(hours=hours)
        
        readings = SensorReading.query.filter(
            SensorReading.timestamp >= since
        ).order_by(SensorReading.timestamp).all()
        
        # Format data for Chart.js
        timestamps = [r.timestamp.strftime('%H:%M:%S') for r in readings]
        values = [getattr(r, parameter) for r in readings]
        
        return jsonify({
            'labels': timestamps,
            'values': values,
            'parameter': parameter
        })
    
    @app.route('/api/simulate', methods=['POST'])
    def api_simulate_data():
        """Endpoint to simulate new sensor data (for development)"""
        data = simulate_sensor_data()
        new_reading = SensorReading(**data)
        db.session.add(new_reading)
        db.session.commit()
        
        # Check if any thresholds are exceeded and create alerts
        alerts = check_thresholds(new_reading)
        
        # Take corrective actions if needed
        if alerts:
            for alert in alerts:
                perform_corrective_action(alert)
        
        return jsonify({"success": True, "reading": new_reading.to_dict()})
    
    @app.route('/history')
    def history():
        """Page to view historical sensor data"""
        # Get available parameters
        parameters = [
            {'id': 'ph', 'name': 'pH'},
            {'id': 'turbidity', 'name': 'Turbidity'},
            {'id': 'dissolved_oxygen', 'name': 'Dissolved Oxygen'},
            {'id': 'water_temp', 'name': 'Water Temperature'},
            {'id': 'air_temp', 'name': 'Air Temperature'},
            {'id': 'humidity', 'name': 'Humidity'},
            {'id': 'co2_level', 'name': 'CO2 Level'},
            {'id': 'ammonia_level', 'name': 'Ammonia Level'}
        ]
        
        # Periods for historical data
        periods = [
            {'hours': 6, 'name': 'Last 6 Hours'},
            {'hours': 12, 'name': 'Last 12 Hours'},
            {'hours': 24, 'name': 'Last 24 Hours'},
            {'hours': 72, 'name': 'Last 3 Days'},
            {'hours': 168, 'name': 'Last Week'}
        ]
        
        return render_template(
            'history.html',
            parameters=parameters,
            periods=periods
        )
    
    @app.route('/alerts')
    def alerts():
        """Page to view and manage alerts"""
        # Get active and recent resolved alerts
        active_alerts = Alert.query.filter_by(resolved=False).order_by(
            desc(Alert.timestamp)).all()
        
        resolved_alerts = Alert.query.filter_by(resolved=True).order_by(
            desc(Alert.timestamp)).limit(10).all()
        
        return render_template(
            'alerts.html',
            active_alerts=active_alerts,
            resolved_alerts=resolved_alerts
        )
    
    @app.route('/api/alerts/resolve/<int:alert_id>', methods=['POST'])
    def resolve_alert(alert_id):
        """API endpoint to mark an alert as resolved"""
        alert = Alert.query.get_or_404(alert_id)
        alert.resolved = True
        alert.resolved_timestamp = datetime.utcnow()
        db.session.commit()
        return jsonify({"success": True})
    
    @app.route('/settings', methods=['GET', 'POST'])
    def settings():
        """Page to configure alert thresholds and automation settings"""
        if request.method == 'POST':
            # Process form submission to update thresholds
            for parameter in request.form.getlist('parameter'):
                threshold = AlertThreshold.query.filter_by(parameter=parameter).first()
                
                if not threshold:
                    threshold = AlertThreshold(parameter=parameter)
                    db.session.add(threshold)
                
                # Update threshold values
                min_value = request.form.get(f'min_{parameter}')
                max_value = request.form.get(f'max_{parameter}')
                
                threshold.min_value = float(min_value) if min_value else None
                threshold.max_value = float(max_value) if max_value else None
                threshold.alert_enabled = f'alert_{parameter}' in request.form
                threshold.auto_correct = f'auto_{parameter}' in request.form
            
            db.session.commit()
            flash('Settings updated successfully', 'success')
            return redirect(url_for('settings'))
        
        # Get current thresholds
        thresholds = AlertThreshold.query.all()
        
        # Ensure all parameters have thresholds defined
        parameters = [
            'ph', 'turbidity', 'dissolved_oxygen', 'water_temp',
            'air_temp', 'humidity', 'co2_level', 'ammonia_level'
        ]
        
        # Create default thresholds for parameters that don't have them
        existing_params = [t.parameter for t in thresholds]
        for param in parameters:
            if param not in existing_params:
                default_values = {
                    'ph': (6.5, 8.0),
                    'turbidity': (None, 10.0),
                    'dissolved_oxygen': (5.0, None),
                    'water_temp': (20.0, 28.0),
                    'air_temp': (18.0, 30.0),
                    'humidity': (40.0, 70.0),
                    'co2_level': (None, 1000.0),
                    'ammonia_level': (None, 0.25)
                }
                
                new_threshold = AlertThreshold(
                    parameter=param,
                    min_value=default_values[param][0],
                    max_value=default_values[param][1],
                    alert_enabled=True,
                    auto_correct=False
                )
                db.session.add(new_threshold)
        
        if len(existing_params) < len(parameters):
            db.session.commit()
            thresholds = AlertThreshold.query.all()
        
        # Parameter display names
        param_names = {
            'ph': 'pH',
            'turbidity': 'Turbidity (NTU)',
            'dissolved_oxygen': 'Dissolved Oxygen (mg/L)',
            'water_temp': 'Water Temperature (°C)',
            'air_temp': 'Air Temperature (°C)',
            'humidity': 'Humidity (%)',
            'co2_level': 'CO2 Level (ppm)',
            'ammonia_level': 'Ammonia Level (ppm)'
        }
        
        return render_template(
            'settings.html',
            thresholds=thresholds,
            param_names=param_names
        )

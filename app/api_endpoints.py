# app/api_endpoints.py
from flask import jsonify, request
from scripts.utils.advanced_reporting import AdvancedReporter
from scripts.utils.geolocation_tracker import GeolocationTracker
from scripts.utils.auto_response_engine import AutomatedResponseEngine
from scripts.utils.multi_channel_alerts import MultiChannelAlertSystem
import json

# Initialize components
reporter = AdvancedReporter()
geolocation = GeolocationTracker()
response_engine = AutomatedResponseEngine()
alert_system = MultiChannelAlertSystem()

def register_api_endpoints(app):
    """Register all API endpoints"""
    
    @app.route('/api/dashboard-data')
    def get_dashboard_data():
        """Get comprehensive dashboard data"""
        data = reporter.generate_dashboard_data()
        return jsonify(data)
    
    @app.route('/api/attack-map-data')
    def get_attack_map_data():
        """Get data for attack map"""
        data = geolocation.get_attack_map_data()
        return jsonify(data)
    
    @app.route('/api/attack-statistics')
    def get_attack_statistics():
        """Get attack statistics"""
        stats = geolocation.get_attack_statistics()
        return jsonify(stats)
    
    @app.route('/api/response-stats')
    def get_response_stats():
        """Get response engine statistics"""
        stats = response_engine.get_response_stats()
        return jsonify(stats)
    
    @app.route('/api/alert-stats')
    def get_alert_stats():
        """Get alert system statistics"""
        stats = alert_system.get_alert_stats()
        return jsonify(stats)
    
    @app.route('/api/generate-report', methods=['POST'])
    def generate_report():
        """Generate and download report"""
        report_type = request.json.get('type', 'daily')
        filename = reporter.generate_comprehensive_report(report_type)
        return jsonify({'filename': filename, 'status': 'success'})
    
    @app.route('/api/blocked-ips')
    def get_blocked_ips():
        """Get currently blocked IPs"""
        # This would query your database
        blocked_ips = list(response_engine.blocked_ips)
        return jsonify({'blocked_ips': blocked_ips, 'count': len(blocked_ips)})
    
    @app.route('/api/system-health')
    def get_system_health():
        """Get system health status"""
        health = {
            'ai_engine': 'ACTIVE',
            'network_monitor': 'ACTIVE',
            'response_engine': 'ACTIVE',
            'alert_system': 'ACTIVE',
            'database': 'HEALTHY',
            'last_update': '2024-01-15 10:30:00',
            'overall_status': 'HEALTHY'
        }
        return jsonify(health)



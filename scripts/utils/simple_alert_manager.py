# scripts/utils/simple_alert_manager.py
import json
import os
from datetime import datetime

class SimpleAlertManager:
    def __init__(self):
        self.alert_log = 'logs/alerts.json'
        os.makedirs('logs', exist_ok=True)
        
    def log_alert(self, alert_data):
        """Log alerts to a JSON file"""
        alert_entry = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'type': alert_data.get('type', 'unknown'),
            'severity': alert_data.get('severity', 'medium'),
            'message': alert_data.get('message', ''),
            'confidence': alert_data.get('probability', 0),
            'source_port': alert_data.get('src_port', 'unknown'),
            'target_port': alert_data.get('dst_port', 'unknown')
        }
        
        # Load existing alerts
        alerts = self.load_alerts()
        alerts.append(alert_entry)
        
        # Save back to file (keep last 100 alerts)
        alerts = alerts[-100:]
        
        with open(self.alert_log, 'w') as f:
            json.dump(alerts, f, indent=2)
        
        print(f"📝 Alert logged: {alert_entry['type']} - {alert_entry['message']}")
        return alert_entry
    
    def load_alerts(self):
        """Load alerts from JSON file"""
        try:
            with open(self.alert_log, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def get_recent_alerts(self, count=10):
        """Get recent alerts"""
        alerts = self.load_alerts()
        return alerts[-count:]
    
    def get_alert_stats(self):
        """Get alert statistics"""
        alerts = self.load_alerts()
        
        if not alerts:
            return {
                'total_alerts': 0,
                'high_severity': 0,
                'attack_types': {}
            }
        
        # Count by type
        attack_types = {}
        high_severity = 0
        
        for alert in alerts:
            attack_type = alert['type']
            attack_types[attack_type] = attack_types.get(attack_type, 0) + 1
            
            if alert['severity'] == 'HIGH':
                high_severity += 1
        
        return {
            'total_alerts': len(alerts),
            'high_severity': high_severity,
            'attack_types': attack_types
        }

# Test the alert manager
if __name__ == "__main__":
    manager = SimpleAlertManager()
    
    # Test with sample alerts
    test_alerts = [
        {'type': 'bruteforce', 'severity': 'HIGH', 'message': 'SSH brute force detected', 'probability': 0.95, 'src_port': 12345, 'dst_port': 22},
        {'type': 'dos', 'severity': 'CRITICAL', 'message': 'DDoS attack detected', 'probability': 0.98, 'src_port': 54321, 'dst_port': 80},
        {'type': 'port_scan', 'severity': 'MEDIUM', 'message': 'Port scanning detected', 'probability': 0.87, 'src_port': 33333, 'dst_port': 443}
    ]
    
    for alert in test_alerts:
        manager.log_alert(alert)
    
    stats = manager.get_alert_stats()
    print(f"📊 Alert Stats: {stats}")


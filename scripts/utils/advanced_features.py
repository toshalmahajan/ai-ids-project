# scripts/utils/advanced_features.py
import json
import smtplib
from email.mime.text import MimeText
from datetime import datetime
import csv
import os

class AdvancedFeatures:
    def __init__(self):
        self.alert_history = []
        self.load_alert_history()
    
    def save_alert_to_csv(self, alert):
        """Save alerts to CSV for historical analysis"""
        filename = 'data/alert_history.csv'
        file_exists = os.path.isfile(filename)
        
        with open(filename, 'a', newline='') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(['timestamp', 'severity', 'type', 'probability', 'src_port', 'dst_port', 'message'])
            
            writer.writerow([
                alert['timestamp'],
                alert['severity'],
                alert['type'],
                alert['probability'],
                alert['src_port'],
                alert['dst_port'],
                alert['message']
            ])
    
    def send_email_alert(self, alert, recipient_email):
        """Send email alerts for critical attacks"""
        try:
            # Email configuration (you'll need to set up these details)
            smtp_server = "smtp.gmail.com"
            port = 587
            sender_email = "your_email@gmail.com"
            password = "your_app_password"
            
            # Create message
            subject = f"🚨 IDS ALERT: {alert['type'].upper()} Attack Detected"
            body = f"""
            AI Intrusion Detection System Alert!
            
            🚨 SECURITY ALERT
            Time: {alert['timestamp']}
            Type: {alert['type'].upper()} Attack
            Severity: {alert['severity']}
            Confidence: {alert['probability']*100:.1f}%
            Target Port: {alert['dst_port']}
            Protocol: {alert.get('protocol', 'TCP')}
            
            Message: {alert['message']}
            
            Immediate action recommended!
            """
            
            msg = MimeText(body)
            msg['Subject'] = subject
            msg['From'] = sender_email
            msg['To'] = recipient_email
            
            # Send email
            server = smtplib.SMTP(smtp_server, port)
            server.starttls()
            server.login(sender_email, password)
            server.send_message(msg)
            server.quit()
            
            print(f"📧 Email alert sent to {recipient_email}")
            return True
            
        except Exception as e:
            print(f"❌ Email failed: {e}")
            return False
    
    def generate_daily_report(self):
        """Generate daily security report"""
        today = datetime.now().strftime('%Y-%m-%d')
        today_alerts = [alert for alert in self.alert_history if alert['timestamp'].startswith(today)]
        
        report = {
            'date': today,
            'total_alerts': len(today_alerts),
            'high_severity': len([a for a in today_alerts if a['severity'] == 'HIGH']),
            'attack_types': {},
            'most_targeted_port': None
        }
        
        # Count attack types
        for alert in today_alerts:
            attack_type = alert['type']
            report['attack_types'][attack_type] = report['attack_types'].get(attack_type, 0) + 1
        
        print(f"📊 Daily Report for {today}:")
        print(f"   Total Alerts: {report['total_alerts']}")
        print(f"   High Severity: {report['high_severity']}")
        print(f"   Attack Types: {report['attack_types']}")
        
        return report
    
    def load_alert_history(self):
        """Load alert history from file"""
        try:
            if os.path.exists('data/alert_history.csv'):
                with open('data/alert_history.csv', 'r') as f:
                    reader = csv.DictReader(f)
                    self.alert_history = list(reader)
        except Exception as e:
            print(f"❌ Error loading alert history: {e}")
    
    def add_alert(self, alert):
        """Add new alert to history"""
        self.alert_history.append(alert)
        self.save_alert_to_csv(alert)
        
        # Send email for high severity alerts
        if alert['severity'] == 'HIGH' and alert['probability'] > 0.9:
            self.send_email_alert(alert, "admin@yourcompany.com")

# Example usage
if __name__ == "__main__":
    advanced = AdvancedFeatures()
    
    # Test with a sample alert
    test_alert = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'severity': 'HIGH',
        'type': 'bruteforce',
        'probability': 0.95,
        'src_port': 54321,
        'dst_port': 22,
        'message': 'Brute force attack detected on SSH port'
    }
    
    advanced.add_alert(test_alert)
    advanced.generate_daily_report()


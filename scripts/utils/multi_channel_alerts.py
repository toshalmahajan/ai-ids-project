# scripts/utils/multi_channel_alerts.py
import smtplib
import requests
import json
import os
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from datetime import datetime
import sqlite3
from twilio.rest import Client
import slack_sdk
from slack_sdk.webhook import WebhookClient
import threading
from dotenv import load_dotenv

load_dotenv()

class MultiChannelAlertSystem:
    def __init__(self):
        self.alert_db = 'logs/alerts.db'
        self.init_alert_database()
        
        # Load configuration
        self.config = {
            'email': {
                'enabled': True,
                'smtp_server': 'smtp.gmail.com',
                'smtp_port': 587,
                'sender_email': os.getenv('ALERT_EMAIL'),
                'sender_password': os.getenv('EMAIL_PASSWORD'),
                'admin_emails': ['admin@yourcompany.com', 'security@yourcompany.com']
            },
            'sms': {
                'enabled': False,  # Set to True if you have Twilio credentials
                'twilio_sid': os.getenv('TWILIO_SID'),
                'twilio_token': os.getenv('TWILIO_TOKEN'),
                'twilio_number': os.getenv('TWILIO_PHONE'),
                'admin_phones': [os.getenv('ADMIN_PHONE')]
            },
            'slack': {
                'enabled': True,
                'webhook_url': os.getenv('SLACK_WEBHOOK'),
                'channel': '#security-alerts'
            },
            'webhook': {
                'enabled': False,
                'urls': [
                    'https://your-company-webhook.com/security-alerts'
                ]
            }
        }
    
    def init_alert_database(self):
        """Initialize alert database"""
        os.makedirs('logs', exist_ok=True)
        
        conn = sqlite3.connect(self.alert_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sent_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                alert_id TEXT,
                channel TEXT,
                recipient TEXT,
                message TEXT,
                status TEXT,
                response_text TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def send_alert(self, alert, severity='MEDIUM'):
        """Send alert through all configured channels"""
        print(f"🔔 Sending multi-channel alert: {alert['type'].upper()}")
        
        # Create alert message
        message = self.create_alert_message(alert, severity)
        
        # Send through all enabled channels
        threads = []
        
        if self.config['email']['enabled']:
            thread = threading.Thread(target=self.send_email_alert, args=(message, alert))
            threads.append(thread)
            thread.start()
        
        if self.config['slack']['enabled']:
            thread = threading.Thread(target=self.send_slack_alert, args=(message, alert))
            threads.append(thread)
            thread.start()
        
        if self.config['sms']['enabled'] and severity in ['HIGH', 'CRITICAL']:
            thread = threading.Thread(target=self.send_sms_alert, args=(message, alert))
            threads.append(thread)
            thread.start()
        
        if self.config['webhook']['enabled']:
            thread = threading.Thread(target=self.send_webhook_alert, args=(message, alert))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        print("✅ All alert channels processed")
    
    def create_alert_message(self, alert, severity):
        """Create formatted alert message"""
        emoji = {
            'LOW': 'ℹ️',
            'MEDIUM': '⚠️', 
            'HIGH': '🚨',
            'CRITICAL': '🚨🚨'
        }.get(severity, '⚠️')
        
        message = {
            'title': f"{emoji} AI IDS Security Alert - {alert['type'].upper()}",
            'severity': severity,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'attack_type': alert['type'],
            'confidence': f"{alert.get('probability', 0.0)*100:.1f}%",
            'source': alert.get('src_ip', 'Unknown'),
            'target': f"Port {alert.get('dst_port', 'Unknown')}",
            'description': alert.get('message', 'Security threat detected'),
            'actions_taken': alert.get('actions', ['Logged', 'Monitoring']),
            'recommendations': self.get_recommendations(alert['type'])
        }
        
        return message
    
    def get_recommendations(self, attack_type):
        """Get recommendations based on attack type"""
        recommendations = {
            'bruteforce': [
                "Implement account lockout policy",
                "Enable two-factor authentication",
                "Review authentication logs"
            ],
            'dos': [
                "Enable rate limiting",
                "Contact ISP for traffic filtering",
                "Consider DDoS protection service"
            ],
            'port_scan': [
                "Review firewall rules",
                "Implement port knocking",
                "Monitor for follow-up attacks"
            ],
            'recon': [
                "Enhance logging and monitoring",
                "Review exposed services",
                "Update threat intelligence"
            ]
        }
        
        return recommendations.get(attack_type, [
            "Review security logs",
            "Update intrusion detection rules",
            "Monitor for additional activity"
        ])
    
    def send_email_alert(self, message, alert):
        """Send email alert"""
        try:
            config = self.config['email']
            
            # Create email message
            msg = MimeMultipart()
            msg['Subject'] = message['title']
            msg['From'] = config['sender_email']
            msg['To'] = ', '.join(config['admin_emails'])
            
            # Create HTML email body
            html_body = self.create_email_html(message)
            msg.attach(MimeText(html_body, 'html'))
            
            # Send email
            with smtplib.SMTP(config['smtp_server'], config['smtp_port']) as server:
                server.starttls()
                server.login(config['sender_email'], config['sender_password'])
                server.send_message(msg)
            
            print("✅ Email alert sent successfully")
            self.log_alert('email', config['admin_emails'][0], message, 'success')
            
        except Exception as e:
            print(f"❌ Email alert failed: {e}")
            self.log_alert('email', 'admin', message, 'failed', str(e))
    
    def create_email_html(self, message):
        """Create HTML email template"""
        color = {
            'LOW': '#3498db',
            'MEDIUM': '#f39c12',
            'HIGH': '#e74c3c',
            'CRITICAL': '#8e44ad'
        }.get(message['severity'], '#f39c12')
        
        return f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="border-left: 4px solid {color}; padding-left: 15px; margin: 20px 0;">
                    <h2 style="color: {color};">{message['title']}</h2>
                    <p><strong>Severity:</strong> <span style="color: {color};">{message['severity']}</span></p>
                    <p><strong>Time:</strong> {message['timestamp']}</p>
                    <p><strong>Attack Type:</strong> {message['attack_type']}</p>
                    <p><strong>Confidence:</strong> {message['confidence']}</p>
                    <p><strong>Source:</strong> {message['source']}</p>
                    <p><strong>Target:</strong> {message['target']}</p>
                </div>
                
                <div style="background: #f8f9fa; padding: 15px; border-radius: 5px;">
                    <h3>📋 Description</h3>
                    <p>{message['description']}</p>
                    
                    <h3>⚡ Actions Taken</h3>
                    <ul>
                        {''.join(f'<li>{action}</li>' for action in message['actions_taken'])}
                    </ul>
                    
                    <h3>🎯 Recommendations</h3>
                    <ul>
                        {''.join(f'<li>{rec}</li>' for rec in message['recommendations'])}
                    </ul>
                </div>
                
                <div style="margin-top: 20px; padding: 10px; background: #e8f4fd; border-radius: 5px;">
                    <p><small>This alert was automatically generated by AI Intrusion Detection System</small></p>
                </div>
            </body>
        </html>
        """
    
    def send_slack_alert(self, message, alert):
        """Send Slack alert"""
        try:
            webhook_url = self.config['slack']['webhook_url']
            if not webhook_url:
                print("❌ Slack webhook URL not configured")
                return
            
            webhook = WebhookClient(webhook_url)
            
            # Create Slack message blocks
            blocks = self.create_slack_blocks(message)
            
            response = webhook.send(blocks=blocks)
            
            if response.status_code == 200:
                print("✅ Slack alert sent successfully")
                self.log_alert('slack', self.config['slack']['channel'], message, 'success')
            else:
                print(f"❌ Slack alert failed: {response.body}")
                self.log_alert('slack', self.config['slack']['channel'], message, 'failed', response.body)
                
        except Exception as e:
            print(f"❌ Slack alert failed: {e}")
            self.log_alert('slack', 'channel', message, 'failed', str(e))
    
    def create_slack_blocks(self, message):
        """Create Slack message blocks"""
        color = {
            'LOW': '#3498db',
            'MEDIUM': '#f39c12', 
            'HIGH': '#e74c3c',
            'CRITICAL': '#8e44ad'
        }.get(message['severity'], '#f39c12')
        
        return [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": message['title']
                }
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*Severity:*\n{message['severity']}"
                    },
                    {
                        "type": "mrkdwn", 
                        "text": f"*Time:*\n{message['timestamp']}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*Attack Type:*\n{message['attack_type']}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*Confidence:*\n{message['confidence']}"
                    }
                ]
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Description:*\n{message['description']}"
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Recommendations:*\n" + "\n".join(f"• {rec}" for rec in message['recommendations'])
                }
            },
            {
                "type": "divider"
            },
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": "🔒 _Automated alert from AI Intrusion Detection System_"
                    }
                ]
            }
        ]
    
    def send_sms_alert(self, message, alert):
        """Send SMS alert via Twilio"""
        try:
            config = self.config['sms']
            if not all([config['twilio_sid'], config['twilio_token'], config['twilio_number']]):
                print("❌ Twilio not properly configured")
                return
            
            client = Client(config['twilio_sid'], config['twilio_token'])
            
            sms_body = f"🚨 IDS Alert: {message['attack_type']} - {message['severity']} severity. Check email for details."
            
            for phone in config['admin_phones']:
                message = client.messages.create(
                    body=sms_body,
                    from_=config['twilio_number'],
                    to=phone
                )
                print(f"✅ SMS alert sent to {phone}")
                self.log_alert('sms', phone, message, 'success')
                
        except Exception as e:
            print(f"❌ SMS alert failed: {e}")
            self.log_alert('sms', 'admin_phone', message, 'failed', str(e))
    
    def send_webhook_alert(self, message, alert):
        """Send alert to webhook"""
        try:
            for webhook_url in self.config['webhook']['urls']:
                response = requests.post(
                    webhook_url,
                    json=message,
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
                
                if response.status_code == 200:
                    print(f"✅ Webhook alert sent to {webhook_url}")
                    self.log_alert('webhook', webhook_url, message, 'success')
                else:
                    print(f"❌ Webhook failed: {response.status_code}")
                    self.log_alert('webhook', webhook_url, message, 'failed', f"HTTP {response.status_code}")
                    
        except Exception as e:
            print(f"❌ Webhook alert failed: {e}")
            self.log_alert('webhook', 'webhook', message, 'failed', str(e))
    
    def log_alert(self, channel, recipient, message, status, response_text=''):
        """Log alert sending attempt"""
        conn = sqlite3.connect(self.alert_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO sent_alerts (timestamp, alert_id, channel, recipient, message, status, response_text)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now(),
            f"{message['attack_type']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            channel,
            recipient,
            json.dumps(message),
            status,
            response_text
        ))
        
        conn.commit()
        conn.close()
    
    def get_alert_stats(self):
        """Get alert system statistics"""
        conn = sqlite3.connect(self.alert_db)
        
        # Channel performance
        channel_stats = pd.read_sql_query('''
            SELECT channel, status, COUNT(*) as count
            FROM sent_alerts 
            WHERE timestamp >= datetime('now', '-7 days')
            GROUP BY channel, status
        ''', conn)
        
        # Recent alerts
        recent_alerts = pd.read_sql_query('''
            SELECT channel, recipient, status, timestamp
            FROM sent_alerts 
            ORDER BY timestamp DESC 
            LIMIT 10
        ''', conn)
        
        conn.close()
        
        return {
            'channel_stats': channel_stats.to_dict('records'),
            'recent_alerts': recent_alerts.to_dict('records'),
            'total_alerts_sent': len(recent_alerts)
        }

# Test the alert system
if __name__ == "__main__":
    alert_system = MultiChannelAlertSystem()
    
    test_alert = {
        'type': 'bruteforce',
        'probability': 0.95,
        'src_ip': '192.168.1.100',
        'dst_port': 22,
        'message': 'Multiple failed SSH login attempts detected',
        'actions': ['IP temporarily blocked', 'Enhanced monitoring enabled']
    }
    
    print("🧪 Testing Multi-Channel Alert System...")
    alert_system.send_alert(test_alert, 'HIGH')
    
    # Show stats
    stats = alert_system.get_alert_stats()
    print(f"📊 Alert Stats: {stats}")


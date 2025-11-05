# scripts/utils/auto_response_engine.py
import subprocess
import requests
import time
import json
import sqlite3
from datetime import datetime, timedelta
import threading
from scapy.all import *
import os

class AutomatedResponseEngine:
    def __init__(self):
        self.blocked_ips = set()
        self.response_log = 'logs/response_actions.log'
        self.blocked_db = 'blocked_ips/blocked_ips.db'
        self.init_databases()
        
        # Response rules configuration
        self.response_rules = {
            'bruteforce': {
                'actions': ['log', 'block_ip', 'alert_admin'],
                'threshold': 3,
                'time_window': 300  # 5 minutes
            },
            'dos': {
                'actions': ['log', 'block_ip', 'enable_rate_limit', 'alert_emergency'],
                'threshold': 1,
                'time_window': 60
            },
            'port_scan': {
                'actions': ['log', 'block_ip_temporary', 'alert_admin'],
                'threshold': 5,
                'time_window': 600
            },
            'recon': {
                'actions': ['log', 'monitor_closely', 'alert_low'],
                'threshold': 2,
                'time_window': 900
            }
        }
        
        # Load previously blocked IPs
        self.load_blocked_ips()
    
    def init_databases(self):
        """Initialize databases for response tracking"""
        os.makedirs('blocked_ips', exist_ok=True)
        os.makedirs('logs', exist_ok=True)
        
        conn = sqlite3.connect(self.blocked_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS blocked_ips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address TEXT UNIQUE,
                reason TEXT,
                severity TEXT,
                blocked_at DATETIME,
                expires_at DATETIME,
                unblocked INTEGER DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS response_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                action TEXT,
                target TEXT,
                reason TEXT,
                success INTEGER
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def load_blocked_ips(self):
        """Load blocked IPs from database"""
        conn = sqlite3.connect(self.blocked_db)
        cursor = conn.cursor()
        
        cursor.execute('SELECT ip_address FROM blocked_ips WHERE unblocked = 0 AND expires_at > datetime("now")')
        active_blocks = cursor.fetchall()
        
        for (ip,) in active_blocks:
            self.blocked_ips.add(ip)
        
        conn.close()
        print(f"✅ Loaded {len(self.blocked_ips)} blocked IPs from database")
    
    def handle_attack(self, alert, packet_info=None):
        """Main method to handle detected attacks"""
        attack_type = alert['type']
        severity = alert['severity']
        confidence = alert.get('probability', 0.0)
        
        print(f"🛡️ Auto-Response: {attack_type.upper()} attack (Severity: {severity}, Confidence: {confidence:.2f})")
        
        # Get response rules for this attack type
        rules = self.response_rules.get(attack_type, {})
        
        # Execute actions based on rules
        for action in rules.get('actions', []):
            self.execute_action(action, alert, packet_info)
        
        # Log the response
        self.log_response('attack_handled', f"{attack_type}_{severity}", alert)
    
    def execute_action(self, action, alert, packet_info):
        """Execute specific response action"""
        try:
            if action == 'log':
                self.log_attack(alert)
                
            elif action == 'block_ip':
                if packet_info and 'src_ip' in packet_info:
                    self.block_ip_firewall(packet_info['src_ip'], alert)
                    
            elif action == 'block_ip_temporary':
                if packet_info and 'src_ip' in packet_info:
                    self.block_ip_temporary(packet_info['src_ip'], alert, hours=1)
                    
            elif action == 'enable_rate_limit':
                self.enable_rate_limiting(alert)
                
            elif action == 'alert_admin':
                self.send_admin_alert(alert)
                
            elif action == 'alert_emergency':
                self.send_emergency_alert(alert)
                
            elif action == 'alert_low':
                self.send_low_priority_alert(alert)
                
            elif action == 'monitor_closely':
                self.enhance_monitoring(alert)
                
        except Exception as e:
            print(f"❌ Action failed {action}: {e}")
            self.log_response('action_failed', action, {'error': str(e)})
    
    def block_ip_firewall(self, ip_address, alert):
        """Block IP address using system firewall"""
        if ip_address in self.blocked_ips:
            return  # Already blocked
        
        try:
            # macOS pfctl command (requires sudo)
            block_command = f"echo 'block in from {ip_address} to any' | sudo pfctl -f -"
            # subprocess.run(block_command, shell=True, check=True)
            
            # For demonstration, we'll simulate the block
            print(f"✅ [SIMULATION] Blocked IP {ip_address} in firewall")
            
            # Add to blocked set
            self.blocked_ips.add(ip_address)
            
            # Log to database
            self.log_blocked_ip(ip_address, alert)
            
            # Log response
            self.log_response('ip_blocked', ip_address, alert)
            
        except Exception as e:
            print(f"❌ Failed to block IP {ip_address}: {e}")
            self.log_response('block_failed', ip_address, {'error': str(e)})
    
    def block_ip_temporary(self, ip_address, alert, hours=1):
        """Temporarily block IP address"""
        expires_at = datetime.now() + timedelta(hours=hours)
        
        try:
            # Simulate temporary block
            print(f"✅ [SIMULATION] Temporarily blocked IP {ip_address} until {expires_at}")
            
            # Add to blocked set
            self.blocked_ips.add(ip_address)
            
            # Schedule unblock
            unblock_thread = threading.Timer(
                hours * 3600, 
                self.unblock_ip, 
                [ip_address]
            )
            unblock_thread.daemon = True
            unblock_thread.start()
            
            # Log to database
            conn = sqlite3.connect(self.blocked_db)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO blocked_ips 
                (ip_address, reason, severity, blocked_at, expires_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (ip_address, alert['type'], alert['severity'], datetime.now(), expires_at))
            conn.commit()
            conn.close()
            
            self.log_response('ip_blocked_temporary', ip_address, {
                'duration_hours': hours,
                'expires_at': expires_at.isoformat()
            })
            
        except Exception as e:
            print(f"❌ Failed to temporarily block IP: {e}")
    
    def unblock_ip(self, ip_address):
        """Unblock IP address"""
        try:
            if ip_address in self.blocked_ips:
                self.blocked_ips.remove(ip_address)
                
                # Update database
                conn = sqlite3.connect(self.blocked_db)
                cursor = conn.cursor()
                cursor.execute(
                    'UPDATE blocked_ips SET unblocked = 1 WHERE ip_address = ?',
                    (ip_address,)
                )
                conn.commit()
                conn.close()
                
                print(f"✅ Unblocked IP {ip_address}")
                self.log_response('ip_unblocked', ip_address, {})
                
        except Exception as e:
            print(f"❌ Failed to unblock IP: {e}")
    
    def enable_rate_limiting(self, alert):
        """Enable rate limiting for DoS protection"""
        try:
            # Simulate rate limiting configuration
            target_port = alert.get('dst_port', 'multiple')
            print(f"✅ Enabled rate limiting on port {target_port}")
            
            # In production, this would configure:
            # - iptables/nftables rules
            # - Web server rate limits
            # - Cloud WAF rules
            
            self.log_response('rate_limiting_enabled', f"port_{target_port}", alert)
            
        except Exception as e:
            print(f"❌ Rate limiting failed: {e}")
    
    def send_admin_alert(self, alert):
        """Send alert to administrator"""
        message = f"🚨 IDS Alert: {alert['type'].upper()} attack detected\n"
        message += f"Severity: {alert['severity']}\n"
        message += f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        message += f"Details: {alert.get('message', 'No additional details')}"
        
        print(f"📧 [SIMULATION] Admin Alert: {message}")
        self.log_response('admin_alert_sent', 'admin', alert)
    
    def send_emergency_alert(self, alert):
        """Send emergency alert"""
        message = f"🚨🚨 EMERGENCY: {alert['type'].upper()} attack in progress!\n"
        message += f"Immediate action required!\n"
        message += f"Severity: {alert['severity']}\n"
        message += f"Confidence: {alert.get('probability', 0.0)*100:.1f}%"
        
        print(f"🚨 [SIMULATION] EMERGENCY Alert: {message}")
        self.log_response('emergency_alert_sent', 'emergency', alert)
    
    def enhance_monitoring(self, alert):
        """Enhance monitoring for suspicious activity"""
        target_ip = alert.get('src_ip', 'unknown')
        print(f"🔍 Enhanced monitoring activated for {target_ip}")
        
        # In production, this would:
        # - Increase logging level
        # - Add to watchlist
        # - Trigger additional analysis
        
        self.log_response('enhanced_monitoring', target_ip, alert)
    
    def log_attack(self, alert):
        """Log attack details"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'attack_type': alert['type'],
            'severity': alert['severity'],
            'confidence': alert.get('probability', 0.0),
            'message': alert.get('message', ''),
            'action_taken': 'logged'
        }
        
        with open(self.response_log, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def log_response(self, action, target, details):
        """Log response action"""
        conn = sqlite3.connect(self.blocked_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO response_logs (timestamp, action, target, reason, success)
            VALUES (?, ?, ?, ?, ?)
        ''', (datetime.now(), action, target, json.dumps(details), 1))
        
        conn.commit()
        conn.close()
    
    def get_response_stats(self):
        """Get response engine statistics"""
        conn = sqlite3.connect(self.blocked_db)
        
        # Current blocked IPs
        blocked_count = len(self.blocked_ips)
        
        # Recent actions
        recent_actions = pd.read_sql_query('''
            SELECT action, COUNT(*) as count 
            FROM response_logs 
            WHERE timestamp >= datetime('now', '-1 day')
            GROUP BY action 
            ORDER BY count DESC
        ''', conn)
        
        # Attack types handled
        attack_stats = pd.read_sql_query('''
            SELECT reason, COUNT(*) as count 
            FROM response_logs 
            WHERE timestamp >= datetime('now', '-7 days')
            GROUP BY reason 
            ORDER BY count DESC
        ''', conn)
        
        conn.close()
        
        return {
            'blocked_ips_count': blocked_count,
            'recent_actions': recent_actions.to_dict('records'),
            'attack_stats': attack_stats.to_dict('records'),
            'engine_status': 'ACTIVE'
        }
    
    def simulate_attack_responses(self):
        """Test the response system with simulated attacks"""
        test_attacks = [
            {
                'type': 'bruteforce',
                'severity': 'HIGH',
                'probability': 0.95,
                'message': 'SSH brute force attempt detected',
                'src_ip': '192.168.1.100'
            },
            {
                'type': 'dos',
                'severity': 'CRITICAL', 
                'probability': 0.98,
                'message': 'DDoS attack in progress',
                'src_ip': '10.0.0.50'
            },
            {
                'type': 'port_scan',
                'severity': 'MEDIUM',
                'probability': 0.87,
                'message': 'Port scanning detected',
                'src_ip': '172.16.0.25'
            }
        ]
        
        print("🧪 Testing Auto-Response Engine...")
        for attack in test_attacks:
            packet_info = {'src_ip': attack['src_ip']}
            self.handle_attack(attack, packet_info)
            time.sleep(1)

# Advanced Threat Intelligence Integration
class ThreatIntelligenceEngine:
    def __init__(self):
        self.threat_feeds = [
            'https://feodotracker.abuse.ch/downloads/ipblocklist.json',
            'https://rules.emergingthreats.net/blockrules/compromised-ips.txt'
        ]
        self.known_malicious_ips = set()
    
    def update_threat_intelligence(self):
        """Update threat intelligence from external feeds"""
        print("🔄 Updating threat intelligence feeds...")
        
        for feed in self.threat_feeds:
            try:
                response = requests.get(feed, timeout=10)
                if response.status_code == 200:
                    self.process_threat_feed(feed, response.text)
            except Exception as e:
                print(f"❌ Failed to fetch threat feed {feed}: {e}")
    
    def process_threat_feed(self, feed_url, content):
        """Process threat intelligence feed"""
        if 'abuse.ch' in feed_url:
            # Process JSON feed
            try:
                data = json.loads(content)
                for entry in data.get('ips', []):
                    self.known_malicious_ips.add(entry.get('ip_address'))
            except:
                pass
        elif 'emergingthreats' in feed_url:
            # Process text feed
            for line in content.split('\n'):
                if line and not line.startswith('#'):
                    self.known_malicious_ips.add(line.strip())
        
        print(f"✅ Threat intelligence updated: {len(self.known_malicious_ips)} known malicious IPs")
    
    def check_ip_reputation(self, ip_address):
        """Check if IP is known malicious"""
        return ip_address in self.known_malicious_ips

if __name__ == "__main__":
    # Test the response engine
    engine = AutomatedResponseEngine()
    engine.simulate_attack_responses()
    
    # Test threat intelligence
    threat_intel = ThreatIntelligenceEngine()
    threat_intel.update_threat_intelligence()

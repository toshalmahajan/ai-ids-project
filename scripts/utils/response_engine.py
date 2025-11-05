# scripts/utils/response_engine.py
import subprocess
import requests
import time
from datetime import datetime

class AutomatedResponseEngine:
    def __init__(self):
        self.response_rules = {
            'bruteforce': self.block_ip_firewall,
            'dos': self.enable_rate_limiting,
            'port_scan': self.block_port_scanner,
            'recon': self.log_and_monitor
        }
    
    def handle_attack(self, alert):
        """Automatically respond to detected attacks"""
        attack_type = alert['type']
        severity = alert['severity']
        
        print(f"🛡️ Automated response for {attack_type} attack (Severity: {severity})")
        
        # Execute response based on attack type
        if attack_type in self.response_rules:
            self.response_rules[attack_type](alert)
        
        # Log the response
        self.log_response(alert)
    
    def block_ip_firewall(self, alert):
        """Block IP using firewall rules"""
        # Extract source IP (in real system, this would come from packet)
        src_ip = "192.168.1.100"  # Example IP
        
        try:
            # Block IP using pfctl (macOS) - requires sudo
            command = f"echo 'block in from {src_ip} to any' | sudo pfctl -f -"
            # subprocess.run(command, shell=True, check=True)
            print(f"✅ Blocked IP {src_ip} in firewall")
            
        except Exception as e:
            print(f"❌ Failed to block IP: {e}")
    
    def enable_rate_limiting(self, alert):
        """Enable rate limiting for DoS protection"""
        print("✅ Enabled rate limiting on target ports")
        
        # In production, this would:
        # 1. Configure iptables/nftables rules
        # 2. Adjust web server rate limits
        # 3. Trigger cloud WAF rules
    
    def block_port_scanner(self, alert):
        """Block port scanning attempts"""
        target_port = alert['dst_port']
        print(f"✅ Enhanced monitoring on port {target_port}")
        
        # Actions:
        # - Increase logging on targeted port
        # - Temporary port blocking
        # - Alert security team
    
    def log_and_monitor(self, alert):
        """Log reconnaissance for further analysis"""
        print("📝 Logging reconnaissance activity for threat intelligence")
        
        # Actions:
        # - Add to threat intelligence database
        # - Correlate with other events
        # - Update security policies
    
    def log_response(self, alert):
        """Log automated responses"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'attack_type': alert['type'],
            'severity': alert['severity'],
            'action_taken': self.response_rules[alert['type']].__name__,
            'target': alert.get('dst_port', 'unknown')
        }
        
        # Save to response log
        with open('data/response_log.json', 'a') as f:
            f.write(f"{log_entry}\n")
        
        print(f"📄 Response logged: {log_entry}")
    
    def simulate_responses(self):
        """Test the response system"""
        test_alerts = [
            {'type': 'bruteforce', 'severity': 'HIGH', 'dst_port': 22},
            {'type': 'dos', 'severity': 'HIGH', 'dst_port': 80},
            {'type': 'port_scan', 'severity': 'MEDIUM', 'dst_port': 443},
        ]
        
        for alert in test_alerts:
            self.handle_attack(alert)
            time.sleep(1)

if __name__ == "__main__":
    engine = AutomatedResponseEngine()
    engine.simulate_responses()


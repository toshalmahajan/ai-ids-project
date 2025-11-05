# scripts/utils/network_monitor.py
import time
import pandas as pd
import numpy as np
import subprocess
import re
from datetime import datetime
import joblib
import os
import random

class NetworkMonitor:
    def __init__(self):
        # Load the trained model and scaler
        self.model = joblib.load('models/ids_random_forest.pkl')
        self.scaler = joblib.load('models/scaler.pkl')
        self.feature_names = joblib.load('models/feature_names.pkl')
        
        # Statistics
        self.stats = {
            'total_packets': 0,
            'normal_packets': 0,
            'attack_packets': 0,
            'start_time': datetime.now(),
            'alerts': []
        }
        
        # Simulated network interfaces (for demo)
        self.interfaces = ['en0', 'en1', 'eth0', 'wlan0']  # Common Mac interfaces
    
    def simulate_network_traffic(self):
        """Simulate realistic network traffic for demo purposes"""
        # 90% normal traffic, 10% attacks
        is_attack = random.random() < 0.1
        
        if not is_attack:
            # Normal traffic patterns
            duration = np.random.uniform(1.0, 300.0)
            protocol = random.choice([6, 17])
            src_bytes = np.random.poisson(1500)
            dst_bytes = np.random.poisson(1200)
            packet_count = np.random.poisson(10)
            connection_state = random.choice([1, 3, 5])
            src_port = random.randint(1024, 65535)
            dst_port = random.choice([22, 80, 443, 3389])
        else:
            # Attack traffic patterns
            attack_type = random.choice(['bruteforce', 'dos', 'port_scan'])
            
            if attack_type == 'bruteforce':
                duration = np.random.uniform(0.1, 2.0)
                protocol = 6
                src_bytes = np.random.poisson(100)
                dst_bytes = np.random.poisson(50)
                packet_count = np.random.poisson(3)
                connection_state = random.choice([2, 4])
                src_port = random.randint(1024, 65535)
                dst_port = 22
                
            elif attack_type == 'dos':
                duration = np.random.uniform(0.01, 0.5)
                protocol = 6
                src_bytes = np.random.poisson(50)
                dst_bytes = np.random.poisson(10)
                packet_count = np.random.poisson(1)
                connection_state = 2
                src_port = random.randint(1024, 65535)
                dst_port = random.choice([80, 443, 3389])
                
            else:  # port_scan
                duration = np.random.uniform(0.05, 1.0)
                protocol = 6
                src_bytes = np.random.poisson(80)
                dst_bytes = np.random.poisson(40)
                packet_count = np.random.poisson(2)
                connection_state = random.choice([2, 4])
                src_port = random.randint(1024, 65535)
                dst_port = random.randint(1, 1000)
        
        # Create feature vector
        features = np.array([[
            duration, protocol, src_bytes, dst_bytes,
            packet_count, connection_state, src_port, dst_port
        ]])
        
        return features, attack_type if is_attack else 'normal'
    
    def detect_intrusion(self, features):
        """Use AI model to detect intrusions"""
        try:
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Make prediction
            prediction = self.model.predict(features_scaled)[0]
            probability = self.model.predict_proba(features_scaled)[0][1]
            
            return prediction, probability
            
        except Exception as e:
            print(f"❌ Prediction error: {e}")
            return 0, 0.0
    
    def generate_alert(self, features, prediction, probability, traffic_type):
        """Generate alert for detected attacks"""
        if prediction == 1:  # Attack detected
            alert = {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'severity': 'HIGH' if probability > 0.8 else 'MEDIUM',
                'type': traffic_type if traffic_type != 'normal' else 'suspicious',
                'probability': round(probability, 4),
                'src_port': int(features[0][6]),
                'dst_port': int(features[0][7]),
                'protocol': 'TCP' if features[0][1] == 6 else 'UDP',
                'message': f"{traffic_type.upper()} attack detected on port {int(features[0][7])}"
            }
            
            # Add to alerts (keep last 50 only)
            self.stats['alerts'].insert(0, alert)
            self.stats['alerts'] = self.stats['alerts'][:50]
            
            return alert
        
        return None
    
    def get_monitoring_stats(self):
        """Get current monitoring statistics"""
        current_time = datetime.now()
        runtime = current_time - self.stats['start_time']
        
        stats = {
            'runtime_seconds': int(runtime.total_seconds()),
            'total_packets': self.stats['total_packets'],
            'normal_packets': self.stats['normal_packets'],
            'attack_packets': self.stats['attack_packets'],
            'attack_percentage': round((self.stats['attack_packets'] / max(1, self.stats['total_packets'])) * 100, 2),
            'alerts_count': len(self.stats['alerts']),
            'current_time': current_time.strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'ACTIVE'
        }
        
        return stats
    
    def run_monitoring_cycle(self):
        """Run one cycle of monitoring (simulated)"""
        # Simulate receiving network traffic
        features, traffic_type = self.simulate_network_traffic()
        
        # Update statistics
        self.stats['total_packets'] += 1
        
        # Detect intrusion
        prediction, probability = self.detect_intrusion(features)
        
        if prediction == 0:
            self.stats['normal_packets'] += 1
            alert = None
        else:
            self.stats['attack_packets'] += 1
            alert = self.generate_alert(features, prediction, probability, traffic_type)
        
        return {
            'features': features[0].tolist(),
            'prediction': int(prediction),
            'probability': round(float(probability), 4),
            'traffic_type': traffic_type,
            'alert': alert
        }

# Test the monitor
if __name__ == "__main__":
    print("🔍 Testing Network Monitor...")
    monitor = NetworkMonitor()
    
    for i in range(10):
        result = monitor.run_monitoring_cycle()
        if result['alert']:
            print(f"🚨 ALERT: {result['alert']['message']}")
        else:
            print(f"✅ Normal traffic: {result['traffic_type']}")
        
        time.sleep(1)


# scripts/utils/dataset_generator.py
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

def generate_network_dataset(num_samples=10000):
    """
    Generate realistic network traffic dataset with normal and attack patterns
    """
    np.random.seed(42)
    random.seed(42)
    
    data = []
    
    for i in range(num_samples):
        # Base features for normal traffic
        if i < num_samples * 0.7:  # 70% normal traffic
            label = 0
            duration = np.random.uniform(1.0, 300.0)  # 1 sec to 5 min
            protocol = random.choice([6, 17])  # TCP=6, UDP=17
            src_bytes = np.random.poisson(1500)
            dst_bytes = np.random.poisson(1200)
            packet_count = np.random.poisson(10)
            connection_state = random.choice([1, 3, 5])  # ESTABLISHED, FIN, etc.
            src_port = random.randint(1024, 65535)
            dst_port = random.choice([22, 80, 443, 3389])  # SSH, HTTP, HTTPS, RDP
            
        else:  # 30% attack traffic
            label = 1
            # Attack patterns
            attack_type = random.choice(['bruteforce', 'dos', 'port_scan', 'recon'])
            
            if attack_type == 'bruteforce':
                duration = np.random.uniform(0.1, 2.0)  # Short connections
                protocol = 6  # TCP
                src_bytes = np.random.poisson(100)
                dst_bytes = np.random.poisson(50)
                packet_count = np.random.poisson(3)
                connection_state = random.choice([2, 4])  # REJECTED, TIMEOUT
                src_port = random.randint(1024, 65535)
                dst_port = 22  # SSH attacks
                
            elif attack_type == 'dos':
                duration = np.random.uniform(0.01, 0.5)  # Very short
                protocol = 6  # TCP
                src_bytes = np.random.poisson(50)
                dst_bytes = np.random.poisson(10)
                packet_count = np.random.poisson(1)
                connection_state = 2  # REJECTED
                src_port = random.randint(1024, 65535)
                dst_port = random.choice([80, 443, 3389])
                
            elif attack_type == 'port_scan':
                duration = np.random.uniform(0.05, 1.0)
                protocol = 6
                src_bytes = np.random.poisson(80)
                dst_bytes = np.random.poisson(40)
                packet_count = np.random.poisson(2)
                connection_state = random.choice([2, 4])
                src_port = random.randint(1024, 65535)
                dst_port = random.randint(1, 1000)  # Scanning various ports
                
            else:  # recon
                duration = np.random.uniform(0.5, 5.0)
                protocol = 6
                src_bytes = np.random.poisson(200)
                dst_bytes = np.random.poisson(100)
                packet_count = np.random.poisson(5)
                connection_state = 1  # ESTABLISHED but suspicious
                src_port = random.randint(1024, 65535)
                dst_port = random.choice([22, 80, 443, 3389, 21, 23])
        
        # Add some noise to make it realistic
        src_bytes = max(0, src_bytes + np.random.randint(-50, 50))
        dst_bytes = max(0, dst_bytes + np.random.randint(-50, 50))
        
        data.append([
            duration, protocol, src_bytes, dst_bytes, 
            packet_count, connection_state, src_port, dst_port, label
        ])
    
    # Create DataFrame
    columns = [
        'duration', 'protocol', 'src_bytes', 'dst_bytes', 
        'packet_count', 'connection_state', 'src_port', 'dst_port', 'label'
    ]
    
    df = pd.DataFrame(data, columns=columns)
    return df

def save_dataset():
    """Generate and save the dataset"""
    print("🔄 Generating network traffic dataset...")
    df = generate_network_dataset(15000)  # 15,000 samples
    
    # Save to CSV
    df.to_csv('data/raw/network_traffic.csv', index=False)
    print(f"✅ Dataset saved! Shape: {df.shape}")
    print(f"📊 Normal traffic: {len(df[df['label']==0])} samples")
    print(f"🚨 Attack traffic: {len(df[df['label']==1])} samples")
    
    return df

if __name__ == "__main__":
    save_dataset()


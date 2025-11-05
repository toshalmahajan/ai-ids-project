# scripts/utils/real_packet_capture.py
import pyshark
import pandas as pd
import numpy as np
from datetime import datetime
import threading
import time

class RealPacketCapture:
    def __init__(self, interface='en0'):
        self.interface = interface
        self.capture = None
        self.is_capturing = False
        self.packet_count = 0
        
    def start_capture(self):
        """Start real packet capture"""
        self.is_capturing = True
        self.capture = pyshark.LiveCapture(interface=self.interface)
        
        print(f"🎯 Starting real packet capture on {self.interface}...")
        
        try:
            for packet in self.capture.sniff_continuously():
                if not self.is_capturing:
                    break
                    
                features = self.extract_features(packet)
                if features:
                    yield features
                    
        except Exception as e:
            print(f"❌ Capture error: {e}")
    
    def stop_capture(self):
        """Stop packet capture"""
        self.is_capturing = False
        if self.capture:
            self.capture.close()
        print("🛑 Packet capture stopped")
    
    def extract_features(self, packet):
        """Extract features from real packets for AI analysis"""
        try:
            # Basic packet information
            if hasattr(packet, 'ip') and hasattr(packet, 'tcp'):
                features = {
                    'timestamp': datetime.now(),
                    'src_ip': packet.ip.src,
                    'dst_ip': packet.ip.dst,
                    'src_port': int(packet.tcp.srcport),
                    'dst_port': int(packet.tcp.dstport),
                    'protocol': 6,  # TCP
                    'packet_length': int(packet.length),
                    'flags': getattr(packet.tcp, 'flags', ''),
                }
                
                self.packet_count += 1
                return features
                
        except Exception as e:
            # Skip packets that don't have the required fields
            pass
            
        return None
    
    def get_capture_stats(self):
        """Get capture statistics"""
        return {
            'interface': self.interface,
            'packet_count': self.packet_count,
            'status': 'ACTIVE' if self.is_capturing else 'INACTIVE',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

# Integration with existing system
def integrate_real_capture():
    """Replace simulation with real capture"""
    capture = RealPacketCapture()
    
    for features in capture.start_capture():
        # Convert to format expected by AI model
        ai_features = convert_to_ai_features(features)
        
        # Send to existing AI detection system
        # prediction = model.predict(ai_features)
        
        print(f"📦 Real packet: {features['src_ip']}:{features['src_port']} -> {features['dst_ip']}:{features['dst_port']}")

if __name__ == "__main__":
    integrate_real_capture()

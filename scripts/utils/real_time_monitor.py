# scripts/utils/real_time_monitor.py
import pyshark
import pandas as pd
import numpy as np
from datetime import datetime
import threading
import time
import json
import subprocess
from scapy.all import *
import warnings
warnings.filterwarnings('ignore')

class RealTimeNetworkMonitor:
    def __init__(self):
        self.is_monitoring = False
        self.stats = {
            'total_packets': 0,
            'tcp_packets': 0,
            'udp_packets': 0,
            'suspicious_packets': 0,
            'start_time': datetime.now(),
            'connections': {}
        }
        self.connection_timeout = 300  # 5 minutes
        
    def get_network_interfaces(self):
        """Get available network interfaces"""
        try:
            result = subprocess.run(['ifconfig'], capture_output=True, text=True)
            interfaces = []
            for line in result.stdout.split('\n'):
                if line and not line.startswith(' ') and ':' in line:
                    interface = line.split(':')[0]
                    if interface not in ['lo', 'bridge']:
                        interfaces.append(interface)
            return interfaces
        except:
            return ['en0', 'en1', 'eth0', 'wlan0']  # Fallback
    
    def start_real_monitoring(self, interface='en0'):
        """Start real packet capture"""
        self.is_monitoring = True
        print(f"🎯 Starting REAL packet capture on {interface}...")
        
        def packet_handler(packet):
            if not self.is_monitoring:
                return
                
            try:
                self.stats['total_packets'] += 1
                features = self.analyze_packet(packet)
                
                if features:
                    # Here you would send to AI model
                    print(f"📦 Packet: {features['src_ip']}:{features['src_port']} -> {features['dst_ip']}:{features['dst_port']}")
                    
            except Exception as e:
                pass  # Skip malformed packets
        
        try:
            # Use scapy for more control
            sniff(iface=interface, prn=packet_handler, store=0)
            
        except Exception as e:
            print(f"❌ Scapy capture failed: {e}")
            # Fallback to pyshark
            self.start_pyshark_capture(interface)
    
    def start_pyshark_capture(self, interface):
        """Alternative capture method using pyshark"""
        try:
            capture = pyshark.LiveCapture(interface=interface)
            for packet in capture.sniff_continuously():
                if not self.is_monitoring:
                    break
                self.analyze_packet(packet)
        except Exception as e:
            print(f"❌ Pyshark capture failed: {e}")
    
    def analyze_packet(self, packet):
        """Analyze packet and extract features"""
        try:
            features = {}
            
            # Extract IP layer information
            if hasattr(packet, 'ip'):
                features['src_ip'] = packet.ip.src
                features['dst_ip'] = packet.ip.dst
                features['protocol'] = packet.ip.proto
                
                # Track connection
                conn_key = f"{packet.ip.src}-{packet.ip.dst}-{packet.ip.proto}"
                if conn_key not in self.stats['connections']:
                    self.stats['connections'][conn_key] = {
                        'start_time': datetime.now(),
                        'packet_count': 0,
                        'total_bytes': 0
                    }
                
                self.stats['connections'][conn_key]['packet_count'] += 1
                self.stats['connections'][conn_key]['total_bytes'] += int(packet.length)
            
            # Extract TCP layer information
            if hasattr(packet, 'tcp'):
                features['src_port'] = packet.tcp.srcport
                features['dst_port'] = packet.tcp.dstport
                features['flags'] = getattr(packet.tcp, 'flags', '')
                self.stats['tcp_packets'] += 1
                
                # Detect suspicious flags
                if 'R' in features['flags'] or 'F' in features['flags']:
                    self.stats['suspicious_packets'] += 1
            
            # Extract UDP layer information
            elif hasattr(packet, 'udp'):
                features['src_port'] = packet.udp.srcport
                features['dst_port'] = packet.udp.dstport
                self.stats['udp_packets'] += 1
            
            features['timestamp'] = datetime.now()
            features['packet_size'] = int(packet.length)
            
            return features
            
        except Exception as e:
            return None
    
    def get_live_stats(self):
        """Get current monitoring statistics"""
        current_time = datetime.now()
        runtime = current_time - self.stats['start_time']
        
        # Clean old connections
        self._clean_old_connections()
        
        stats = {
            'runtime_seconds': int(runtime.total_seconds()),
            'total_packets': self.stats['total_packets'],
            'tcp_packets': self.stats['tcp_packets'],
            'udp_packets': self.stats['udp_packets'],
            'suspicious_packets': self.stats['suspicious_packets'],
            'active_connections': len(self.stats['connections']),
            'packets_per_second': self.stats['total_packets'] / max(1, runtime.total_seconds()),
            'status': 'ACTIVE' if self.is_monitoring else 'INACTIVE',
            'current_time': current_time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return stats
    
    def _clean_old_connections(self):
        """Remove connections older than timeout"""
        current_time = datetime.now()
        expired_connections = []
        
        for conn_key, conn_data in self.stats['connections'].items():
            if (current_time - conn_data['start_time']).total_seconds() > self.connection_timeout:
                expired_connections.append(conn_key)
        
        for conn_key in expired_connections:
            del self.stats['connections'][conn_key]
    
    def stop_monitoring(self):
        """Stop packet capture"""
        self.is_monitoring = False
        print("🛑 Real-time monitoring stopped")

# Integration with main system
class EnhancedNetworkMonitor:
    def __init__(self):
        self.real_monitor = RealTimeNetworkMonitor()
        self.ai_engine = None
        
    def initialize_ai(self):
        """Initialize AI engine for real-time detection"""
        try:
            from advanced_ai_engine import AdvancedAIEngine
            self.ai_engine = AdvancedAIEngine()
            self.ai_engine.load_models()
            print("✅ AI Engine initialized for real-time detection")
        except Exception as e:
            print(f"❌ AI initialization failed: {e}")
    
    def start_enhanced_monitoring(self, interface='en0'):
        """Start monitoring with AI detection"""
        if not self.ai_engine:
            self.initialize_ai()
        
        print(f"🚀 Starting Enhanced Monitoring on {interface}")
        self.real_monitor.start_real_monitoring(interface)
    
    def get_comprehensive_stats(self):
        """Get combined statistics"""
        network_stats = self.real_monitor.get_live_stats()
        
        # Add AI-specific stats
        if self.ai_engine:
            network_stats['ai_status'] = 'ACTIVE'
            network_stats['models_loaded'] = len(self.ai_engine.models)
        else:
            network_stats['ai_status'] = 'INACTIVE'
        
        return network_stats

# Test real monitoring
if __name__ == "__main__":
    monitor = EnhancedNetworkMonitor()
    
    # Get available interfaces
    interfaces = monitor.real_monitor.get_network_interfaces()
    print(f"📡 Available interfaces: {interfaces}")
    
    # Start on first available interface
    if interfaces:
        try:
            monitor.start_enhanced_monitoring(interfaces[0])
        except KeyboardInterrupt:
            print("\n🛑 Monitoring stopped by user")
            monitor.real_monitor.stop_monitoring()

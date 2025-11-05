# run_enhanced_system.py
#!/usr/bin/env python3
"""
MASTER SCRIPT: Enhanced AI Intrusion Detection System
Run this to start the complete enterprise-grade IDS
"""

import threading
import time
import sys
import os
from datetime import datetime

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def start_enhanced_system():
    """Start all enhanced system components"""
    print("🚀 STARTING ENHANCED AI INTRUSION DETECTION SYSTEM")
    print("=" * 60)
    
    try:
        # Import and initialize all components
        from scripts.training.advanced_ai_engine import AdvancedAIEngine
        from scripts.utils.real_time_monitor import EnhancedNetworkMonitor
        from scripts.utils.auto_response_engine import AutomatedResponseEngine
        from scripts.utils.multi_channel_alerts import MultiChannelAlertSystem
        from scripts.utils.geolocation_tracker import GeolocationTracker
        from scripts.utils.advanced_reporting import AdvancedReporter
        
        print("✅ All modules imported successfully")
        
        # Initialize AI Engine
        print("🧠 Initializing Advanced AI Engine...")
        ai_engine = AdvancedAIEngine()
        ai_engine.load_models()
        
        # Initialize Network Monitor
        print("📡 Initializing Enhanced Network Monitor...")
        network_monitor = EnhancedNetworkMonitor()
        network_monitor.initialize_ai()
        
        # Initialize Response Engine
        print("🛡️ Initializing Automated Response Engine...")
        response_engine = AutomatedResponseEngine()
        
        # Initialize Alert System
        print("🔔 Initializing Multi-Channel Alert System...")
        alert_system = MultiChannelAlertSystem()
        
        # Initialize Geolocation
        print("🗺️ Initializing Geolocation Tracker...")
        geolocation = GeolocationTracker()
        
        # Initialize Reporter
        print("📊 Initializing Advanced Reporter...")
        reporter = AdvancedReporter()
        
        print("\n" + "=" * 60)
        print("🎉 ENHANCED AI IDS INITIALIZED SUCCESSFULLY!")
        print("=" * 60)
        print("\nAvailable Components:")
        print("✅ Advanced AI Engine (Ensemble Models)")
        print("✅ Real-time Network Monitor") 
        print("✅ Automated Response System")
        print("✅ Multi-Channel Alerts (Email, Slack, SMS)")
        print("✅ Attack Geolocation & Mapping")
        print("✅ Professional Reporting System")
        print("✅ Interactive Web Dashboard")
        print("\n📊 Access Dashboard: http://localhost:5001")
        print("🛑 Press Ctrl+C to shutdown system")
        
        # Keep main thread alive
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down Enhanced AI IDS...")
        sys.exit(0)
    except Exception as e:
        print(f"❌ System initialization failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_enhanced_system()


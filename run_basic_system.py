#!/usr/bin/env python3
"""
BASIC SYSTEM: AI Intrusion Detection System
Run this if the enhanced version has dependency issues
"""

import sys
import os

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def start_basic_system():
    """Start the basic (original) system components"""
    print("🚀 STARTING AI INTRUSION DETECTION SYSTEM (BASIC MODE)")
    print("=" * 60)
    
    try:
        # Import basic components (these should work)
        from scripts.training.train_model import IDSModelTrainer
        from scripts.utils.network_monitor import NetworkMonitor
        
        print("✅ Basic modules imported successfully")
        
        # Check if model exists, train if not
        model_path = 'models/ids_random_forest.pkl'
        if not os.path.exists(model_path):
            print("🤖 Training AI model...")
            trainer = IDSModelTrainer()
            trainer.run_training_pipeline()
        else:
            print("✅ AI model found and ready")
        
        print("📡 Network monitor ready")
        print("🎯 Real-time detection system initialized")
        
        print("\n" + "=" * 60)
        print("🎉 BASIC AI IDS READY!")
        print("=" * 60)
        print("\nAvailable in Basic Mode:")
        print("✅ AI Threat Detection")
        print("✅ Real-time Monitoring") 
        print("✅ Interactive Dashboard")
        print("✅ Attack Alerts")
        print("✅ Basic Statistics")
        print("\n📊 Start dashboard: python app/app.py")
        print("🛑 Press Ctrl+C to exit")
        
        # Test the network monitor
        print("\n🧪 Testing network monitor...")
        monitor = NetworkMonitor()
        for i in range(5):
            result = monitor.run_monitoring_cycle()
            status = "🚨 ATTACK" if result['prediction'] == 1 else "✅ NORMAL"
            print(f"Test {i+1}: {status} - {result['traffic_type']}")
        
        print("\n✅ System test completed successfully!")
        
        # Keep main thread alive
        import time
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down AI IDS...")
        sys.exit(0)
    except Exception as e:
        print(f"❌ System initialization failed: {e}")
        print("\n💡 TROUBLESHOOTING:")
        print("1. Run: pip install xgboost")
        print("2. Run: python scripts/training/train_model.py")
        print("3. Try: python app/app.py (dashboard only)")
        sys.exit(1)

if __name__ == "__main__":
    start_basic_system()


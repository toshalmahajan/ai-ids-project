#!/usr/bin/env python3
"""Test if all imports work"""

import sys
import os

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("🧪 Testing imports...")

try:
    from scripts.training.advanced_ai_engine import AdvancedAIEngine
    print("✅ AdvancedAIEngine imported")
except Exception as e:
    print(f"❌ AdvancedAIEngine failed: {e}")

try:
    from scripts.utils.geolocation_tracker import GeolocationTracker
    print("✅ GeolocationTracker imported")
except Exception as e:
    print(f"❌ GeolocationTracker failed: {e}")

try:
    from scripts.utils.auto_response_engine import AutomatedResponseEngine
    print("✅ AutomatedResponseEngine imported")
except Exception as e:
    print(f"❌ AutomatedResponseEngine failed: {e}")

try:
    from app.api_endpoints import register_api_endpoints
    print("✅ API endpoints imported")
except Exception as e:
    print(f"❌ API endpoints failed: {e}")

print("\n🎉 Import test completed!")

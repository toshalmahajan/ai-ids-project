# scripts/utils/geolocation_tracker.py - SIMPLIFIED VERSION
import json
import pandas as pd
from datetime import datetime
import random
import os

class GeolocationTracker:
    def __init__(self):
        self.attack_data = []
        
    def ip_to_location(self, ip_address):
        """Mock geolocation for demonstration"""
        # In a real system, you'd use a geolocation API
        cities = [
            {'city': 'New York', 'lat': 40.7128, 'lon': -74.0060, 'country': 'United States'},
            {'city': 'London', 'lat': 51.5074, 'lon': -0.1278, 'country': 'United Kingdom'},
            {'city': 'Tokyo', 'lat': 35.6762, 'lon': 139.6503, 'country': 'Japan'},
            {'city': 'Moscow', 'lat': 55.7558, 'lon': 37.6173, 'country': 'Russia'},
            {'city': 'Beijing', 'lat': 39.9042, 'lon': 116.4074, 'country': 'China'},
        ]
        
        city = random.choice(cities)
        return {
            'ip': ip_address,
            'latitude': city['lat'],
            'longitude': city['lon'], 
            'city': city['city'],
            'country': city['country'],
            'isp': 'Mock ISP'
        }
    
    def log_attack_location(self, ip_address, attack_type, severity):
        """Log attack with mock geographic information"""
        location = self.ip_to_location(ip_address)
        
        attack_record = {
            'ip': ip_address,
            'lat': location['latitude'],
            'lng': location['longitude'],
            'city': location['city'],
            'country': location['country'],
            'type': attack_type,
            'severity': severity,
            'count': 1,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        self.attack_data.append(attack_record)
        return location
    
    def get_attack_map_data(self):
        """Get data for attack map visualization"""
        return self.attack_data[-20:]  # Last 20 attacks
    
    def get_attack_statistics(self):
        """Get attack statistics for dashboard"""
        if not self.attack_data:
            return {
                'countries': [],
                'attack_types': [],
                'total_attacks': 0
            }
        
        # Mock statistics
        return {
            'countries': [
                {'country': 'United States', 'attack_count': 15},
                {'country': 'China', 'attack_count': 8},
                {'country': 'Russia', 'attack_count': 5}
            ],
            'attack_types': [
                {'attack_type': 'bruteforce', 'count': 12},
                {'attack_type': 'port_scan', 'count': 8},
                {'attack_type': 'dos', 'count': 5}
            ],
            'total_attacks': len(self.attack_data)
        }


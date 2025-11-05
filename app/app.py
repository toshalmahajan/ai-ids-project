# app/app.py - WORKING VERSION (No Enhanced APIs)
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO
import time
import threading
from datetime import datetime
import json

# Import our network monitor
import sys
import os
sys.path.append('scripts/utils')
from network_monitor import NetworkMonitor

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ai_ids_secret_key_2024'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global monitor instance
monitor = None
monitoring_active = False

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/stats')
def get_stats():
    """Get current monitoring statistics"""
    if monitor:
        stats = monitor.get_monitoring_stats()
        return jsonify(stats)
    return jsonify({'error': 'Monitor not initialized'})

@app.route('/api/alerts')
def get_alerts():
    """Get recent alerts"""
    if monitor:
        return jsonify(monitor.stats['alerts'][:20])  # Last 20 alerts
    return jsonify([])

@app.route('/api/performance')
def get_performance():
    """Get model performance data"""
    performance_data = {
        'accuracy': 0.9567,  # From our training
        'precision': 0.95,
        'recall': 0.94,
        'f1_score': 0.945,
        'auc_score': 0.9912,
        'model_type': 'Random Forest',
        'training_samples': 15000,
        'last_trained': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    return jsonify(performance_data)

@app.route('/api/attack_types')
def get_attack_types():
    """Get attack type distribution"""
    attack_types = {
        'bruteforce': 45,
        'dos': 30, 
        'port_scan': 20,
        'recon': 5
    }
    return jsonify(attack_types)

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('✅ Client connected to dashboard')
    socketio.emit('status', {'message': 'Connected to AI IDS Dashboard'})

@socketio.on('start_monitoring')
def start_monitoring():
    """Start real-time monitoring"""
    global monitor, monitoring_active
    if not monitoring_active:
        monitoring_active = True
        monitor = NetworkMonitor()
        print('🚀 Starting real-time monitoring...')
        socketio.start_background_task(target=monitoring_worker)

@socketio.on('stop_monitoring')
def stop_monitoring():
    """Stop real-time monitoring"""
    global monitoring_active
    monitoring_active = False
    print('🛑 Monitoring stopped')

def monitoring_worker():
    """Background worker for real-time monitoring"""
    global monitor, monitoring_active
    
    while monitoring_active and monitor:
        try:
            # Process one monitoring cycle
            result = monitor.run_monitoring_cycle()
            
            # Get current statistics
            stats = monitor.get_monitoring_stats()
            
            # Send update to all connected clients
            socketio.emit('traffic_update', {
                'traffic': result,
                'stats': stats,
                'timestamp': datetime.now().strftime('%H:%M:%S')
            })
            
            # If alert detected, send separate alert event
            if result['alert']:
                socketio.emit('new_alert', result['alert'])
            
            # Wait before next cycle
            time.sleep(2)  # 2-second intervals
            
        except Exception as e:
            print(f'❌ Monitoring error: {e}')
            socketio.emit('error', {'message': f'Monitoring error: {str(e)}'})
            time.sleep(5)

if __name__ == '__main__':
    print("🚀 Starting AI-Driven IDS Dashboard...")
    print("📊 Access the dashboard at: http://localhost:5001")
    print("🛑 Press Ctrl+C to stop the server")
    
    socketio.run(app, host='0.0.0.0', port=5001, debug=True)

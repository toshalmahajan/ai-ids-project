// app/static/js/advanced_attack_map.js
class AdvancedAttackMap {
    constructor(mapElementId) {
        this.mapElementId = mapElementId;
        this.map = null;
        this.attackMarkers = [];
        this.attackLines = [];
        this.heatmapLayer = null;
    }
    
    initializeMap() {
        // Initialize Leaflet map
        this.map = L.map(this.mapElementId).setView([20, 0], 2);
        
        // Add tile layer
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(this.map);
        
        // Initialize heatmap layer
        this.initializeHeatmap();
        
        console.log("🗺️ Advanced attack map initialized");
    }
    
    initializeHeatmap() {
        // Create heatmap layer
        this.heatmapLayer = L.heatLayer([], {
            radius: 25,
            blur: 15,
            maxZoom: 17,
            gradient: {
                0.4: 'blue',
                0.6: 'cyan',
                0.7: 'lime',
                0.8: 'yellow',
                1.0: 'red'
            }
        }).addTo(this.map);
    }
    
    updateAttackData(attackData) {
        // Clear previous markers
        this.clearMarkers();
        
        // Update heatmap
        const heatmapPoints = [];
        
        attackData.forEach(attack => {
            // Add marker for each attack
            this.addAttackMarker(attack);
            
            // Add to heatmap
            heatmapPoints.push([attack.lat, attack.lng, attack.count || 1]);
        });
        
        // Update heatmap data
        this.heatmapLayer.setLatLngs(heatmapPoints);
        
        // Add attack flow lines (from source to your location)
        this.addAttackFlowLines(attackData);
    }
    
    addAttackMarker(attack) {
        const severityColor = this.getSeverityColor(attack.severity);
        const attackTypeIcon = this.getAttackTypeIcon(attack.type);
        
        // Create custom marker
        const marker = L.circleMarker([attack.lat, attack.lng], {
            color: severityColor,
            fillColor: severityColor,
            fillOpacity: 0.7,
            radius: 8 + (attack.count || 1)
        }).addTo(this.map);
        
        // Create popup content
        const popupContent = `
            <div class="attack-popup">
                <h4>🚨 ${attack.type.toUpperCase()} Attack</h4>
                <p><strong>Location:</strong> ${attack.city}, ${attack.country}</p>
                <p><strong>IP:</strong> ${attack.ip}</p>
                <p><strong>Severity:</strong> <span style="color:${severityColor}">${attack.severity}</span></p>
                <p><strong>Attempts:</strong> ${attack.count || 1}</p>
                <p><strong>Last Seen:</strong> ${new Date(attack.timestamp).toLocaleString()}</p>
            </div>
        `;
        
        marker.bindPopup(popupContent);
        this.attackMarkers.push(marker);
    }
    
    addAttackFlowLines(attackData) {
        // Your location (customize this)
        const yourLocation = [40.7128, -74.0060]; // New York as example
        
        attackData.forEach(attack => {
            const line = L.polyline([
                [attack.lat, attack.lng], // Attack source
                yourLocation // Your location
            ], {
                color: this.getSeverityColor(attack.severity),
                weight: 2,
                opacity: 0.6,
                dashArray: '5, 10'
            }).addTo(this.map);
            
            this.attackLines.push(line);
        });
    }
    
    getSeverityColor(severity) {
        const colors = {
            'LOW': 'green',
            'MEDIUM': 'orange', 
            'HIGH': 'red',
            'CRITICAL': 'purple'
        };
        return colors[severity] || 'gray';
    }
    
    getAttackTypeIcon(attackType) {
        const icons = {
            'bruteforce': '🔑',
            'dos': '💥',
            'port_scan': '🔍',
            'recon': '👁️'
        };
        return icons[attackType] || '⚠️';
    }
    
    clearMarkers() {
        this.attackMarkers.forEach(marker => this.map.removeLayer(marker));
        this.attackLines.forEach(line => this.map.removeLayer(line));
        this.attackMarkers = [];
        this.attackLines = [];
    }
    
    // Real-time updates
    startLiveUpdates() {
        setInterval(() => {
            this.fetchLatestAttacks();
        }, 5000); // Update every 5 seconds
    }
    
    async fetchLatestAttacks() {
        try {
            const response = await fetch('/api/attack-map-data');
            const attackData = await response.json();
            this.updateAttackData(attackData);
        } catch (error) {
            console.error('Error fetching attack data:', error);
        }
    }
}

// Initialize map when page loads
document.addEventListener('DOMContentLoaded', function() {
    const attackMap = new AdvancedAttackMap('attackMap');
    attackMap.initializeMap();
    attackMap.startLiveUpdates();
});


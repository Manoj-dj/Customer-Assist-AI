class SmartKioskDashboard {
    constructor() {
        this.ws = null;
        this.isConnected = false;
        this.alertsCount = 0;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        
        // API Base URL
        this.apiBaseUrl = 'http://localhost:8000';
        this.wsUrl = 'ws://localhost:8000/ws/alerts';
        
        this.init();
    }
    
    async init() {
        console.log('Initializing Smart Kiosk Dashboard...');
        
        // Initialize WebSocket connection
        this.connectWebSocket();
        
        // Load initial system status
        await this.loadSystemStatus();
        await this.loadConfiguration();
        
        // Set up periodic status updates
        setInterval(() => this.loadSystemStatus(), 10000); // Every 10 seconds
        
        console.log('Dashboard initialized successfully');
    }
    
    // WebSocket Connection Management
    connectWebSocket() {
        try {
            this.updateConnectionStatus('connecting', 'Connecting to backend...');
            
            this.ws = new WebSocket(this.wsUrl);
            
            this.ws.onopen = () => {
                console.log('WebSocket connected');
                this.isConnected = true;
                this.reconnectAttempts = 0;
                this.updateConnectionStatus('connected', 'Connected to backend');
                this.showToast('Connection established', 'Connected to Smart Kiosk backend', 'success');
            };
            
            this.ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    console.log('Received WebSocket message:', data);
                    
                    if (data.type === 'alert') {
                        this.handleAlert(data.data);
                    }
                } catch (error) {
                    console.error('Error parsing WebSocket message:', error);
                }
            };
            
            this.ws.onclose = () => {
                console.log('WebSocket connection closed');
                this.isConnected = false;
                this.updateConnectionStatus('disconnected', 'Connection lost');
                
                // Attempt to reconnect
                if (this.reconnectAttempts < this.maxReconnectAttempts) {
                    this.reconnectAttempts++;
                    console.log(`Reconnect attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts}`);
                    setTimeout(() => this.connectWebSocket(), 3000);
                } else {
                    this.showToast('Connection failed', 'Unable to connect to backend. Please check if the server is running.', 'error');
                }
            };
            
            this.ws.onerror = (error) => {
                console.error('WebSocket error:', error);
                this.updateConnectionStatus('disconnected', 'Connection error');
            };
            
        } catch (error) {
            console.error('Failed to create WebSocket connection:', error);
            this.updateConnectionStatus('disconnected', 'Connection failed');
        }
    }
    
    // Load System Status from API
    async loadSystemStatus() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/api/v1/alerts/status`);
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            const status = await response.json();
            console.log('System status loaded:', status);
            
            this.updateSystemStatus(status);
            
        } catch (error) {
            console.error('Failed to load system status:', error);
            this.updateSystemStatusError();
        }
    }
    
    // Load Configuration from API
    async loadConfiguration() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/api/v1/config`);
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            const config = await response.json();
            console.log('Configuration loaded:', config);
            
            this.updateConfiguration(config);
            
        } catch (error) {
            console.error('Failed to load configuration:', error);
        }
    }
    
    // Update Connection Status UI
    updateConnectionStatus(status, text) {
        const statusElement = document.getElementById('connectionStatus');
        const statusIcon = document.getElementById('statusIcon');
        const statusText = document.getElementById('statusText');
        
        statusElement.className = `connection-status ${status}`;
        statusText.textContent = text;
        
        switch (status) {
            case 'connected':
                statusIcon.className = 'fas fa-circle';
                break;
            case 'connecting':
                statusIcon.className = 'fas fa-circle';
                break;
            case 'disconnected':
                statusIcon.className = 'fas fa-circle';
                break;
        }
    }
    
    // Update System Status UI
    updateSystemStatus(status) {
        // Backend Status
        this.updateStatusCard('backendStatus', 'backendCard', 
            status.status === 'running', 'Backend Online', 'Backend Offline');
        
        // Camera Status
        this.updateStatusCard('cameraStatus', 'cameraCard',
            status.camera_connected, 'ESP32-CAM Connected', 'ESP32-CAM Disconnected');
        
        // Model Status
        this.updateStatusCard('modelStatus', 'modelCard',
            status.model_loaded, 'YOLO Model Loaded', 'YOLO Model Not Loaded');
        
        // Active Connections
        document.getElementById('activeConnections').textContent = status.active_connections || 0;
    }
    
    // Update System Status Error
    updateSystemStatusError() {
        this.updateStatusCard('backendStatus', 'backendCard', false, 'Backend Online', 'Backend Offline');
        this.updateStatusCard('cameraStatus', 'cameraCard', false, 'ESP32-CAM Connected', 'ESP32-CAM Disconnected');
        this.updateStatusCard('modelStatus', 'modelCard', false, 'YOLO Model Loaded', 'YOLO Model Not Loaded');
        document.getElementById('activeConnections').textContent = '0';
    }
    
    // Helper function to update status cards
    updateStatusCard(elementId, cardId, isOnline, onlineText, offlineText) {
        const element = document.getElementById(elementId);
        const card = document.getElementById(cardId);
        
        if (isOnline) {
            element.className = 'status-indicator online';
            element.innerHTML = `<i class="fas fa-circle"></i><span>${onlineText}</span>`;
            card.style.borderLeft = '4px solid var(--success-color)';
        } else {
            element.className = 'status-indicator offline';
            element.innerHTML = `<i class="fas fa-circle"></i><span>${offlineText}</span>`;
            card.style.borderLeft = '4px solid var(--danger-color)';
        }
    }
    
    // Update Configuration UI
    updateConfiguration(config) {
        const configGrid = document.getElementById('configGrid');
        configGrid.innerHTML = '';
        
        const configItems = [
            { key: 'Target Classes', value: config.target_classes ? config.target_classes.join(', ') : 'N/A' },
            { key: 'Consecutive Predictions', value: config.consecutive_predictions_needed || 'N/A' },
            { key: 'Confidence Threshold', value: config.confidence_threshold ? `${(config.confidence_threshold * 100).toFixed(0)}%` : 'N/A' },
            { key: 'Processing FPS', value: config.processing_fps || 'N/A' },
            { key: 'Cooldown Epochs', value: config.cooldown_epochs || 'N/A' }
        ];
        
        configItems.forEach(item => {
            const configCard = document.createElement('div');
            configCard.className = 'config-card';
            configCard.innerHTML = `
                <h4>${item.key}</h4>
                <div class="value">${item.value}</div>
            `;
            configGrid.appendChild(configCard);
        });
    }
    
    // Handle incoming alerts
    handleAlert(alertData) {
        console.log('Handling alert:', alertData);
        
        // Update alerts count
        this.alertsCount++;
        document.getElementById('totalAlerts').textContent = this.alertsCount;
        
        // Remove "no alerts" message if present
        const noAlerts = document.getElementById('noAlerts');
        if (noAlerts) {
            noAlerts.style.display = 'none';
        }
        
        // Add alert to alerts container
        this.addAlertCard(alertData);
        
        // Show toast notification
        this.showToast(
            'Customer Alert',
            `${alertData.message} (Confidence: ${(alertData.confidence * 100).toFixed(1)}%)`,
            'error'
        );
        
        // Play notification sound (optional)
        this.playNotificationSound();
    }
    
    // Add alert card to UI
    addAlertCard(alertData) {
        const alertsContainer = document.getElementById('alertsContainer');
        
        const alertCard = document.createElement('div');
        alertCard.className = 'alert-card';
        
        const confidenceLevel = alertData.confidence >= 0.8 ? 'high' : 'medium';
        const timestamp = new Date(alertData.timestamp).toLocaleString();
        
        alertCard.innerHTML = `
            <div class="alert-icon ${confidenceLevel}">
                <i class="fas fa-exclamation-triangle"></i>
            </div>
            <div class="alert-content">
                <div class="alert-title">Customer Assistance Required</div>
                <div class="alert-message">${alertData.message}</div>
                <div class="alert-meta">
                    <span><i class="fas fa-map-marker-alt"></i> ${alertData.kiosk_id}</span>
                    <span><i class="fas fa-clock"></i> ${timestamp}</span>
                    <span class="confidence-badge ${confidenceLevel}">
                        ${(alertData.confidence * 100).toFixed(1)}% Confidence
                    </span>
                </div>
            </div>
        `;
        
        // Insert at the top of the container
        if (alertsContainer.firstChild) {
            alertsContainer.insertBefore(alertCard, alertsContainer.firstChild);
        } else {
            alertsContainer.appendChild(alertCard);
        }
        
        // Remove old alerts (keep max 10)
        const alerts = alertsContainer.querySelectorAll('.alert-card');
        if (alerts.length > 10) {
            alerts[alerts.length - 1].remove();
        }
    }
    
    // Show toast notification
    showToast(title, message, type = 'info') {
        const toastContainer = document.getElementById('toastContainer');
        
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        toast.innerHTML = `
            <div class="toast-header">
                <div class="toast-title">${title}</div>
                <button class="toast-close" onclick="this.parentElement.parentElement.remove()">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="toast-message">${message}</div>
        `;
        
        toastContainer.appendChild(toast);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            if (toast.parentElement) {
                toast.remove();
            }
        }, 5000);
    }
    
    // Play notification sound (optional)
    playNotificationSound() {
        // You can add audio notification here
        try {
            const audio = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBziY4vCf');
            audio.volume = 0.3;
            audio.play().catch(e => console.log('Audio play failed:', e));
        } catch (error) {
            console.log('Audio notification not supported');
        }
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new SmartKioskDashboard();
});

// Handle page visibility change
document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
        console.log('Page hidden - maintaining connections');
    } else {
        console.log('Page visible - refreshing status');
        if (window.dashboard) {
            window.dashboard.loadSystemStatus();
        }
    }
});

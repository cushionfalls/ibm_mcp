// Agentic Bob - WebSocket Client & UI Controller

class BobClient {
    constructor() {
        this.ws = null;
        this.isConnected = false;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        
        this.elements = {
            messageInput: document.getElementById('message-input'),
            sendButton: document.getElementById('send-button'),
            sendText: document.getElementById('send-text'),
            sendLoading: document.getElementById('send-loading'),
            eventStream: document.getElementById('event-stream'),
            toolsList: document.getElementById('tools-list'),
            connectionStatus: document.getElementById('connection-status'),
            toolsCount: document.getElementById('tools-count'),
            clearEvents: document.getElementById('clear-events'),
            refreshTools: document.getElementById('refresh-tools')
        };
        
        this.init();
    }
    
    init() {
        this.connect();
        this.setupEventListeners();
        this.loadTools();
    }
    
    connect() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws`;
        
        try {
            this.ws = new WebSocket(wsUrl);
            
            this.ws.onopen = () => this.onConnect();
            this.ws.onmessage = (event) => this.onMessage(event);
            this.ws.onclose = () => this.onDisconnect();
            this.ws.onerror = (error) => this.onError(error);
        } catch (error) {
            console.error('WebSocket connection error:', error);
            this.onDisconnect();
        }
    }
    
    onConnect() {
        this.isConnected = true;
        this.reconnectAttempts = 0;
        this.updateConnectionStatus(true);
        this.addEvent('connected', '✅ Connected to Bob', 'success');
    }
    
    onDisconnect() {
        this.isConnected = false;
        this.updateConnectionStatus(false);
        
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            this.addEvent('reconnecting', `🔄 Reconnecting... (${this.reconnectAttempts}/${this.maxReconnectAttempts})`, 'warning');
            setTimeout(() => this.connect(), 2000 * this.reconnectAttempts);
        } else {
            this.addEvent('disconnected', '❌ Connection lost. Please refresh the page.', 'error');
        }
    }
    
    onError(error) {
        console.error('WebSocket error:', error);
    }
    
    onMessage(event) {
        try {
            const data = JSON.parse(event.data);
            this.handleEvent(data);
        } catch (error) {
            console.error('Error parsing message:', error);
        }
    }
    
    handleEvent(event) {
        const { type, data } = event;
        
        switch (type) {
            case 'connected':
                this.updateToolsCount(data.tools_count);
                break;
                
            case 'planning':
                this.addEvent('planning', `🧠 ${data.message}`, 'planning');
                break;
                
            case 'plan_complete':
                const actionText = data.action === 'generate_tool' ? 'Creating new tool' : 'Using existing tool';
                this.addEvent('plan_complete', `✓ ${actionText}: ${data.tool_name || 'unknown'}`, 'planning', data.reasoning);
                break;
                
            case 'generating':
                this.addEvent('generating', `⚡ ${data.message}`, 'generating');
                break;
                
            case 'validating':
                this.addEvent('validating', `🔍 ${data.message}`, 'generating');
                break;
                
            case 'validation_complete':
                this.addEvent('validation_complete', `✓ Code validated successfully`, 'success');
                break;
                
            case 'registering':
                this.addEvent('registering', `📝 ${data.message}`, 'generating');
                break;
                
            case 'tool_created':
                this.addEvent('tool_created', `✅ Tool created: ${data.name}`, 'success', data.description);
                this.loadTools();
                break;
                
            case 'executing':
                this.addEvent('executing', `⚙️ Executing: ${data.tool}`, 'executing', JSON.stringify(data.parameters, null, 2));
                break;
                
            case 'result':
                const output = typeof data.output === 'object' ? JSON.stringify(data.output, null, 2) : data.output;
                this.addEvent('result', `✅ Success! (${data.duration_ms}ms)`, 'success', output);
                this.setLoading(false);
                break;
                
            case 'error':
                this.addEvent('error', `❌ Error: ${data.message}`, 'error', data.error);
                this.setLoading(false);
                break;
                
            case 'final_result':
                if (data.success) {
                    this.addEvent('final', `🎉 Task completed successfully!`, 'success');
                } else {
                    this.addEvent('final', `⚠️ Task failed: ${data.message}`, 'error');
                }
                this.setLoading(false);
                break;
                
            case 'tools_list':
                this.updateToolsList(data.tools);
                this.updateToolsCount(data.count);
                break;
        }
    }
    
    setupEventListeners() {
        // Send message
        this.elements.sendButton.addEventListener('click', () => this.sendMessage());
        this.elements.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendMessage();
        });
        
        // Clear events
        this.elements.clearEvents.addEventListener('click', () => this.clearEvents());
        
        // Refresh tools
        this.elements.refreshTools.addEventListener('click', () => this.loadTools());
        
        // Example buttons
        document.querySelectorAll('.example-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const message = btn.getAttribute('data-message');
                this.elements.messageInput.value = message;
                this.sendMessage();
            });
        });
    }
    
    sendMessage() {
        const message = this.elements.messageInput.value.trim();
        
        if (!message) return;
        if (!this.isConnected) {
            alert('Not connected to server. Please wait...');
            return;
        }
        
        // Add user message to stream
        this.addEvent('user', `💬 You: ${message}`, 'welcome');
        
        // Send via WebSocket
        this.ws.send(JSON.stringify({
            type: 'chat',
            message: message
        }));
        
        // Clear input and set loading
        this.elements.messageInput.value = '';
        this.setLoading(true);
    }
    
    loadTools() {
        if (!this.isConnected) return;
        
        this.ws.send(JSON.stringify({
            type: 'get_tools'
        }));
    }
    
    addEvent(type, text, className = '', details = null) {
        const eventItem = document.createElement('div');
        eventItem.className = `event-item ${className}`;
        
        const icon = this.getEventIcon(type);
        
        eventItem.innerHTML = `
            <span class="event-icon">${icon}</span>
            <div class="event-text">
                ${text}
                ${details ? `<div class="event-details">${this.escapeHtml(details)}</div>` : ''}
            </div>
        `;
        
        this.elements.eventStream.appendChild(eventItem);
        this.elements.eventStream.scrollTop = this.elements.eventStream.scrollHeight;
    }
    
    getEventIcon(type) {
        const icons = {
            connected: '✅',
            disconnected: '❌',
            reconnecting: '🔄',
            user: '💬',
            planning: '🧠',
            generating: '⚡',
            executing: '⚙️',
            success: '✅',
            error: '❌',
            warning: '⚠️'
        };
        return icons[type] || '📡';
    }
    
    clearEvents() {
        this.elements.eventStream.innerHTML = '';
        this.addEvent('cleared', '🗑️ Events cleared', 'welcome');
    }
    
    updateToolsList(tools) {
        if (!tools || tools.length === 0) {
            this.elements.toolsList.innerHTML = '<div class="loading">No tools registered yet</div>';
            return;
        }
        
        this.elements.toolsList.innerHTML = tools.map(tool => `
            <div class="tool-item">
                <div class="tool-name">${this.escapeHtml(tool.name)}</div>
                <div class="tool-description">${this.escapeHtml(tool.description || 'No description')}</div>
            </div>
        `).join('');
    }
    
    updateConnectionStatus(connected) {
        if (connected) {
            this.elements.connectionStatus.textContent = 'Connected';
            this.elements.connectionStatus.className = 'status-badge connected';
        } else {
            this.elements.connectionStatus.textContent = 'Disconnected';
            this.elements.connectionStatus.className = 'status-badge disconnected';
        }
    }
    
    updateToolsCount(count) {
        this.elements.toolsCount.textContent = `Tools: ${count}`;
    }
    
    setLoading(loading) {
        this.elements.sendButton.disabled = loading;
        this.elements.messageInput.disabled = loading;
        
        if (loading) {
            this.elements.sendText.style.display = 'none';
            this.elements.sendLoading.style.display = 'inline';
        } else {
            this.elements.sendText.style.display = 'inline';
            this.elements.sendLoading.style.display = 'none';
        }
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.bobClient = new BobClient();
});

// Made with Bob

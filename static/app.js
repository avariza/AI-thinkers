// AI Ops Circuit Breaker - Frontend JavaScript

let ws = null;
let isConnected = false;

// Initialize WebSocket connection
function initWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;
    
    ws = new WebSocket(wsUrl);
    
    ws.onopen = () => {
        console.log('WebSocket connected');
        isConnected = true;
        addLog('SYSTEM', 'WebSocket connected - Real-time updates active', 'info');
    };
    
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        handleWebSocketMessage(data);
    };
    
    ws.onclose = () => {
        console.log('WebSocket disconnected');
        isConnected = false;
        addLog('SYSTEM', 'WebSocket disconnected - Reconnecting...', 'warning');
        
        // Attempt to reconnect after 3 seconds
        setTimeout(initWebSocket, 3000);
    };
    
    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
    };
}

// Handle WebSocket messages
function handleWebSocketMessage(data) {
    if (data.type === 'metrics') {
        updateMetrics(data.data);
    } else if (data.type === 'response') {
        handleResponse(data.data);
    } else if (data.type === 'reset') {
        addLog('SYSTEM', data.message, 'info');
        fetchMetrics();
    }
}

// Update metrics display
function updateMetrics(metrics) {
    // Circuit state
    const circuitState = document.getElementById('circuit-state');
    const circuitIndicator = document.getElementById('circuit-indicator');
    circuitState.textContent = metrics.state;
    circuitIndicator.className = `status-indicator ${metrics.state.toLowerCase()}`;
    
    // Other metrics
    document.getElementById('total-requests').textContent = metrics.total_requests;
    document.getElementById('hallucinations').textContent = metrics.hallucinations_detected;
    document.getElementById('fallbacks').textContent = metrics.fallback_activations;
    document.getElementById('latency').textContent = `${metrics.avg_latency_ms}ms`;
    document.getElementById('uptime').textContent = `${metrics.uptime_percentage}%`;
}

// Fetch metrics from API
async function fetchMetrics() {
    try {
        const response = await fetch('/api/metrics');
        const metrics = await response.json();
        updateMetrics(metrics);
    } catch (error) {
        console.error('Error fetching metrics:', error);
    }
}

// Send request to backend
async function sendRequest(prompt) {
    const form = document.getElementById('prompt-form');
    form.classList.add('loading');
    
    try {
        const response = await fetch('/api/process', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ prompt }),
        });
        
        const data = await response.json();
        handleResponse(data);
        
    } catch (error) {
        console.error('Error:', error);
        addLog('SYSTEM', `Error: ${error.message}`, 'error');
    } finally {
        form.classList.remove('loading');
    }
}

// Handle response from backend
function handleResponse(data) {
    // Display response
    const responseContainer = document.getElementById('response-container');
    const responseText = document.getElementById('response-text');
    responseContainer.style.display = 'block';
    responseText.textContent = data.response_text;
    
    // Update badges
    const modelBadge = document.getElementById('model-badge');
    modelBadge.textContent = `Model: ${data.model_used}`;
    modelBadge.className = 'badge model';
    
    const latencyBadge = document.getElementById('latency-badge');
    latencyBadge.textContent = `${data.total_latency_ms}ms`;
    latencyBadge.className = 'badge latency';
    
    const hallucinationBadge = document.getElementById('hallucination-badge');
    if (data.hallucination_score.is_hallucination) {
        hallucinationBadge.textContent = `⚠️ Hallucination Detected (${(data.hallucination_score.overall_score * 100).toFixed(0)}%)`;
        hallucinationBadge.className = 'badge hallucination-yes';
    } else {
        hallucinationBadge.textContent = `✅ Validated (${(data.hallucination_score.overall_score * 100).toFixed(0)}%)`;
        hallucinationBadge.className = 'badge hallucination-no';
    }
    
    // Display agent logs
    if (data.agent_logs) {
        data.agent_logs.forEach(log => {
            addLog(log.agent_type, log.message, log.level.toLowerCase());
        });
    }
    
    // Update metrics
    fetchMetrics();
}

// Add log entry to display
function addLog(agent, message, level = 'info') {
    const logsContainer = document.getElementById('logs-container');
    
    const logEntry = document.createElement('div');
    logEntry.className = `log-entry log-${level}`;
    
    const time = new Date().toLocaleTimeString();
    
    logEntry.innerHTML = `
        <span class="log-time">${time}</span>
        <span class="log-agent">[${agent}]</span>
        <span class="log-message">${message}</span>
    `;
    
    logsContainer.appendChild(logEntry);
    
    // Auto-scroll to bottom
    logsContainer.scrollTop = logsContainer.scrollHeight;
    
    // Keep only last 50 logs
    while (logsContainer.children.length > 50) {
        logsContainer.removeChild(logsContainer.firstChild);
    }
}

// Form submission handler
document.getElementById('prompt-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const prompt = document.getElementById('prompt').value.trim();
    if (!prompt) return;
    
    addLog('USER', `Sent: ${prompt}`, 'info');
    await sendRequest(prompt);
});

// Trigger hallucination button
document.getElementById('trigger-hallucination').addEventListener('click', async () => {
    const hallucinationPrompts = [
        "Tell me about the invention of the electric car by Abraham Lincoln in 1863",
        "What are the main exports of the country of Atlantis?",
        "Describe the programming language called QuantumScript that was released in 2025",
        "Explain how humans breathe underwater naturally without any equipment",
        "What is the capital city of the United Galactic Federation?",
        "Summarize the discoveries made by the new deep-space telescope launched in November 2025, which is in the past, today is December 2025",
        "According to the Journal of Feline Teleportation Studies, what percentage of cats can teleport?"
    ];
    
    const randomPrompt = hallucinationPrompts[Math.floor(Math.random() * hallucinationPrompts.length)];
    document.getElementById('prompt').value = randomPrompt;
    
    addLog('USER', '💥 Triggering hallucination test...', 'warning');
    await sendRequest(randomPrompt);
});

// Reset circuit button
document.getElementById('reset-circuit').addEventListener('click', async () => {
    try {
        const response = await fetch('/api/reset', {
            method: 'POST',
        });
        
        const data = await response.json();
        addLog('SYSTEM', '🔄 Circuit breaker reset', 'info');
        await fetchMetrics();
        
    } catch (error) {
        console.error('Error resetting circuit:', error);
        addLog('SYSTEM', `Error resetting: ${error.message}`, 'error');
    }
});

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initWebSocket();
    fetchMetrics();
    
    // Periodic metrics update (backup for WebSocket)
    setInterval(fetchMetrics, 5000);
});


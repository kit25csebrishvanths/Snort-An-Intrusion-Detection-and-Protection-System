let alertChart = null;
let lastAlertCount = 0;

// Initialize the Doughnut Chart
function initChart() {
    const canvas = document.getElementById('attackChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.font.family = "'Inter', sans-serif";
    
    alertChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: [], // Will be populated dynamically
            datasets: [{
                data: [],
                backgroundColor: [
                    '#ef4444', // Red
                    '#f59e0b', // Orange
                    '#3b82f6', // Blue
                    '#10b981', // Green
                    '#8b5cf6', // Violet
                    '#ec4899', // Pink
                ],
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '75%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true,
                        pointStyle: 'circle'
                    }
                }
            },
            animation: {
                animateScale: true,
                animateRotate: true
            }
        }
    });
}

// Fetch stats and update charts and top cards
async function fetchStats() {
    try {
        const response = await fetch('/api/stats');
        const json = await response.json();
        if (json.status === 'success') {
            const stats = json.stats;
            
            // Update cards with simple counter animation
            const totalAlertsEl = document.getElementById('total-alerts');
            if (totalAlertsEl) {
                totalAlertsEl.textContent = stats.total_alerts;
                document.getElementById('high-severity').textContent = stats.high_severity;
                document.getElementById('medium-severity').textContent = stats.medium_severity;
                document.getElementById('low-severity').textContent = stats.low_severity;
            }
            
            // Update Chart
            if (alertChart) {
                const types = Object.keys(stats.attack_types);
                const counts = Object.values(stats.attack_types);
                
                alertChart.data.labels = types;
                alertChart.data.datasets[0].data = counts;
                alertChart.update();
            }
        }
    } catch (e) {
        console.error('Error fetching stats:', e);
    }
}

// Fetch alerts list and render table
async function fetchAlerts() {
    try {
        const response = await fetch('/api/alerts');
        const json = await response.json();
        if (json.status === 'success') {
            const alerts = json.data;
            const tbody = document.getElementById('alerts-body');
            if (!tbody) return;
            
            // If new alerts came in, re-render
            if (alerts.length !== lastAlertCount) {
                lastAlertCount = alerts.length;
                
                tbody.innerHTML = ''; // Clear existing
                
                alerts.forEach((alert, index) => {
                    const tr = document.createElement('tr');
                    // Add animation class if it's the very first row
                    if(index === 0) tr.classList.add('new-alert');
                    
                    tr.innerHTML = `
                        <td>${alert.timestamp}</td>
                        <td style="color: #3b82f6; font-family: monospace;">${alert.source_ip}</td>
                        <td style="color: #10b981; font-family: monospace;">${alert.dest_ip}</td>
                        <td>${alert.alert_type}</td>
                        <td><span class="badge ${alert.severity}">${alert.severity}</span></td>
                        <td>${alert.protocol}</td>
                    `;
                    tbody.appendChild(tr);
                });
            }
        }
    } catch (e) {
        console.error('Error fetching alerts:', e);
    }
}

// Main polling loop
function startPolling() {
    // Initial fetch
    fetchStats();
    fetchAlerts();
    
    // Poll every 2 seconds
    setInterval(() => {
        fetchStats();
        fetchAlerts();
    }, 2000);
}

document.addEventListener('DOMContentLoaded', () => {
    initChart();
    startPolling();

    // Theme logic
    const themeKey = 'nids-snort-theme';
    const savedTheme = localStorage.getItem(themeKey) || 'dark';
    
    // Apply saved theme on load
    if (savedTheme === 'light') {
        document.body.classList.add('light-mode');
    }

    // Settings page: Initialize toggle state and add listener
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        themeToggle.checked = (savedTheme === 'light');
        themeToggle.addEventListener('change', (e) => {
            const newTheme = e.target.checked ? 'light' : 'dark';
            localStorage.setItem(themeKey, newTheme);
            if (newTheme === 'light') {
                document.body.classList.add('light-mode');
            } else {
                document.body.classList.remove('light-mode');
            }
        });
    }

    // Settings page: Clear Data Button
    const clearDataBtn = document.getElementById('clear-data-btn');
    if (clearDataBtn) {
        clearDataBtn.addEventListener('click', async () => {
            if (confirm("Are you sure you want to completely clear all historical Snort alert data?")) {
                try {
                    const response = await fetch('/api/clear-data', { method: 'POST' });
                    const result = await response.json();
                    if (result.status === 'success') {
                        alert('Alert database wiped successfully.');
                    } else {
                        alert('Failed to clear database: ' + (result.message || 'Unknown error'));
                    }
                } catch (err) {
                    console.error('Error clearing data:', err);
                    alert('Network error occurred while trying to clear data.');
                }
            }
        });
    }
});

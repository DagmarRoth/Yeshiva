// NPSE Yeshiva Funding Database - Main Application

let allYeshivas = [];

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadYeshivas();

    document.getElementById('searchBtn').addEventListener('click', performSearch);
    document.getElementById('searchInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') performSearch();
    });
    document.getElementById('exportBtn').addEventListener('click', exportData);
});

// Load statistics
function loadStats() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                document.getElementById('statYeshivas').textContent = data.yeshiva_count;
                document.getElementById('statTransactions').textContent = data.transaction_count.toLocaleString();
                document.getElementById('statProperties').textContent = data.property_count.toLocaleString();
                document.getElementById('statTotal').textContent = '$' + formatCurrency(data.total_funding);
            }
        })
        .catch(error => console.error('Error loading stats:', error));
}

// Load all yeshivas
function loadYeshivas() {
    fetch('/api/search')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                allYeshivas = data.yeshivas || [];
                displayYeshivas(allYeshivas);
            }
        })
        .catch(error => console.error('Error loading yeshivas:', error));
}

// Perform search
function performSearch() {
    const query = document.getElementById('searchInput').value;
    fetch(`/api/search?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                displayYeshivas(data.yeshivas || []);
            }
        })
        .catch(error => console.error('Error searching:', error));
}

// Display yeshivas
function displayYeshivas(yeshivas) {
    const container = document.getElementById('resultsContainer');

    if (yeshivas.length === 0) {
        container.innerHTML = '<div class="loading">No institutions found matching your search.</div>';
        return;
    }

    container.innerHTML = yeshivas.map(yeshiva => createYeshivaCard(yeshiva)).join('');
}

// Create yeshiva card
function createYeshivaCard(yeshiva) {
    return `
        <a href="/yeshiva/${yeshiva.id}" class="yeshiva-card">
            <div class="yeshiva-name">${escapeHtml(yeshiva.name)}</div>
            <div class="yeshiva-address">${escapeHtml(yeshiva.address)}</div>
            <div class="yeshiva-stats">
                <div class="stat-item">
                    <div class="stat-item-value">${yeshiva.foil_transaction_count}</div>
                    <div class="stat-item-label">Transactions</div>
                </div>
                <div class="stat-item">
                    <div class="stat-item-value">$${formatCurrency(yeshiva.foil_funding)}</div>
                    <div class="stat-item-label">Funding</div>
                </div>
                <div class="stat-item">
                    <div class="stat-item-value">${yeshiva.acris_property_records}</div>
                    <div class="stat-item-label">Properties</div>
                </div>
            </div>
        </a>
    `;
}

// Format currency
function formatCurrency(value) {
    if (value >= 1000000) {
        return (value / 1000000).toFixed(1) + 'M';
    } else if (value >= 1000) {
        return (value / 1000).toFixed(1) + 'K';
    } else {
        return value.toFixed(0);
    }
}

// Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Export data as CSV
function exportData() {
    window.location.href = '/api/export-csv';
}

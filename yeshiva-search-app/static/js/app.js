// NPSE Yeshiva Funding Database - Main Application

let allYeshivas = [];

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    loadYeshivas();
    loadCharts();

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

// Abbreviate institution names for charts
function abbreviateNames(yeshivas) {
    const abbreviations = {
        'BNEI SHIMON YISROEL OF SOPRON': 'Sopron',
        'YESHIVA YESODE HATORAH': 'Yesode Hatorah',
        'YESHIVA BNOS AHAVAS ISRAEL': 'Ahavas Israel',
        'MOSDOS CHASIDEI SQ-T Y Y BORO PARK': 'Chasidei Boro Park',
        'BOBOVER YESHIVA BNEI ZION': 'Bobover Bnei Zion',
        'YESHIVA BOYAN': 'Boyan',
        'TALMUD TORAH OF KASHO': 'Kasho',
        'YESHIVA TIFERES BUNIM': 'Tiferes Bunim',
        'YESHIVA MACHZIKEI HADAS': 'Machzikei Hadas'
    };

    return yeshivas.map(y => ({
        ...y,
        displayName: abbreviations[y.name] || y.name
    }));
}

// Load charts
function loadCharts() {
    fetch('/api/search')
        .then(response => response.json())
        .then(data => {
            if (data.success && data.yeshivas) {
                const abbreviated = abbreviateNames(data.yeshivas);
                createFundingChart(abbreviated);
                createHomeFundingTypeChart(data.yeshivas);
            }
        })
        .catch(error => console.error('Error loading charts:', error));
}

// Create funding by institution chart
function createFundingChart(yeshivas) {
    const ctx = document.getElementById('fundingChart');
    if (!ctx) return;

    const labels = yeshivas.map(y => y.displayName);
    const data = yeshivas.map(y => y.foil_funding);
    const colors = [
        '#059669', '#10b981', '#6ee7b7', '#d1fae5', '#ecfdf5',
        '#047857', '#065f46', '#034e3b', '#012622'
    ];

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Funding ($)',
                data: data,
                backgroundColor: colors,
                borderColor: '#059669',
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    ticks: {
                        maxRotation: 45,
                        minRotation: 0,
                        font: {
                            size: 11
                        }
                    }
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '$' + (value / 1000).toFixed(0) + 'K';
                        }
                    }
                }
            }
        }
    });
}

// Create transaction count chart
function createTransactionChart(yeshivas) {
    const ctx = document.getElementById('transactionChart');
    if (!ctx) return;

    const labels = yeshivas.map(y => y.displayName);
    const data = yeshivas.map(y => y.foil_transaction_count);
    const colors = [
        '#059669', '#10b981', '#6ee7b7', '#d1fae5', '#ecfdf5',
        '#047857', '#065f46', '#034e3b', '#012622'
    ];

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Transactions',
                data: data,
                backgroundColor: colors,
                borderColor: '#059669',
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    ticks: {
                        maxRotation: 45,
                        minRotation: 0,
                        font: {
                            size: 11
                        }
                    }
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 5
                    }
                }
            }
        }
    });
}

// Create home page funding by type chart
function createHomeFundingTypeChart(yeshivas) {
    const ctx = document.getElementById('fundingTypeChart');
    if (!ctx) return;

    // Fetch actual funding breakdown by type
    fetch('/api/funding-by-type')
        .then(response => response.json())
        .then(data => {
            if (data.success && data.funding_by_type) {
                const labels = Object.keys(data.funding_by_type);
                const amounts = Object.values(data.funding_by_type);
                const colors = ['#059669', '#10b981', '#6ee7b7', '#d1fae5'];

                new Chart(ctx, {
                    type: 'doughnut',
                    data: {
                        labels: labels,
                        datasets: [{
                            data: amounts,
                            backgroundColor: colors,
                            borderColor: '#fff',
                            borderWidth: 2
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: true,
                        plugins: {
                            legend: {
                                position: 'bottom'
                            }
                        }
                    }
                });
            }
        })
        .catch(error => console.error('Error loading funding by type:', error));
}

// Export data as CSV
function exportData() {
    window.location.href = '/api/export-csv';
}

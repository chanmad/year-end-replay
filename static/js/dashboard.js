// Dashboard functionality and interactions

let monthlyChart = null;
let topItemsChart = null;

// Initialize dashboard with data
function initializeDashboard(data) {
    if (!data) {
        console.error('No dashboard data provided');
        return;
    }
    
    // Store data globally for access by other functions
    window.dashboardData = data;
    
    // Initialize charts
    initializeCharts(data);
    
    // Initialize animations
    initializeDashboardAnimations();
    
    // Initialize interactive elements
    initializeInteractiveElements();
    
    console.log('Dashboard initialized successfully');
}

// Initialize all charts
function initializeCharts(data) {
    try {
        // Monthly activity chart
        if (data.monthlyBreakdown) {
            monthlyChart = ChartUtils.createMonthlyChart('monthlyChart', data.monthlyBreakdown);
            
            if (monthlyChart) {
                // Animate chart after a delay
                setTimeout(() => {
                    ChartUtils.animateChart(monthlyChart);
                }, 500);
            }
        }
        
        // Top items chart (channels or rating distribution)
        if (data.dataType === 'youtube' && data.topChannels) {
            topItemsChart = ChartUtils.createTopItemsChart('topItemsChart', data.topChannels, 'youtube');
        } else if (data.dataType === 'yelp' && data.ratingDistribution) {
            topItemsChart = ChartUtils.createTopItemsChart('topItemsChart', data.ratingDistribution, 'yelp');
        }
        
        if (topItemsChart) {
            // Animate chart after a delay
            setTimeout(() => {
                ChartUtils.animateChart(topItemsChart);
            }, 800);
        }
        
    } catch (error) {
        console.error('Error initializing charts:', error);
    }
}

// Initialize dashboard-specific animations
function initializeDashboardAnimations() {
    // Animate stat cards on load
    const statCards = document.querySelectorAll('.stat-card-large');
    statCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(30px) scale(0.95)';
        card.style.transition = 'all 0.6s cubic-bezier(0.4, 0, 0.2, 1)';
        
        setTimeout(() => {
            card.style.opacity = '1';
            card.style.transform = 'translateY(0) scale(1)';
        }, index * 150);
    });
    
    // Animate counter numbers
    setTimeout(() => {
        animateCounters();
    }, 500);
    
    // Animate progress bars in top lists
    setTimeout(() => {
        animateProgressBars();
    }, 1000);
    
    // Animate insight cards
    const insightItems = document.querySelectorAll('.insight-item');
    insightItems.forEach((item, index) => {
        item.style.opacity = '0';
        item.style.transform = 'translateY(20px)';
        item.style.transition = 'all 0.6s ease';
        
        setTimeout(() => {
            item.style.opacity = '1';
            item.style.transform = 'translateY(0)';
        }, 1500 + (index * 200));
    });
}

// Animate counter numbers
function animateCounters() {
    const counters = document.querySelectorAll('.stat-number-large');
    
    counters.forEach(counter => {
        const text = counter.textContent;
        const target = parseFloat(text.replace(/[^0-9.]/g, ''));
        
        if (!isNaN(target)) {
            counter.textContent = '0';
            ChartUtils.animateCountUp(counter, target, 2000);
        }
    });
}

// Animate progress bars in top lists
function animateProgressBars() {
    const progressBars = document.querySelectorAll('.bar-fill');
    
    progressBars.forEach((bar, index) => {
        const targetWidth = bar.style.width;
        bar.style.width = '0%';
        
        setTimeout(() => {
            bar.style.width = targetWidth;
        }, index * 100);
    });
}

// Initialize interactive elements
function initializeInteractiveElements() {
    // Add hover effects to chart cards
    const chartCards = document.querySelectorAll('.chart-card');
    chartCards.forEach(card => {
        card.addEventListener('mouseenter', handleChartCardHover);
        card.addEventListener('mouseleave', handleChartCardLeave);
    });
    
    // Add click handlers for stat cards
    const statCards = document.querySelectorAll('.stat-card-large');
    statCards.forEach(card => {
        card.addEventListener('click', handleStatCardClick);
    });
    
    // Add smooth scrolling to action buttons
    const actionButtons = document.querySelectorAll('.action-buttons .btn');
    actionButtons.forEach(button => {
        button.addEventListener('click', handleActionButtonClick);
    });
    
    // Initialize tooltip functionality
    initializeTooltips();
}

// Handle chart card hover effects
function handleChartCardHover(event) {
    const card = event.currentTarget;
    card.style.transform = 'translateY(-5px) scale(1.02)';
    card.style.boxShadow = '0 12px 40px rgba(0, 0, 0, 0.4)';
    card.style.borderColor = '#1DB954';
}

function handleChartCardLeave(event) {
    const card = event.currentTarget;
    card.style.transform = 'translateY(0) scale(1)';
    card.style.boxShadow = '0 8px 32px rgba(0, 0, 0, 0.3)';
    card.style.borderColor = '#30363D';
}

// Handle stat card clicks for detail view
function handleStatCardClick(event) {
    const card = event.currentTarget;
    
    // Add pulse animation
    card.style.animation = 'pulse 0.3s ease';
    
    setTimeout(() => {
        card.style.animation = '';
    }, 300);
    
    // Could implement modal or detail view here
    console.log('Stat card clicked:', card);
}

// Handle action button clicks
function handleActionButtonClick(event) {
    const button = event.currentTarget;
    const originalText = button.innerHTML;
    
    // Add loading state
    if (button.href && button.href.includes('generate_image')) {
        event.preventDefault();
        button.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Generating...';
        button.style.pointerEvents = 'none';
        
        // Simulate image generation delay
        setTimeout(() => {
            window.location.href = button.href;
            button.innerHTML = originalText;
            button.style.pointerEvents = 'auto';
        }, 2000);
    }
}

// Initialize tooltips
function initializeTooltips() {
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    
    tooltipElements.forEach(element => {
        element.addEventListener('mouseenter', showTooltip);
        element.addEventListener('mouseleave', hideTooltip);
    });
}

function showTooltip(event) {
    const element = event.currentTarget;
    const text = element.dataset.tooltip;
    
    const tooltip = document.createElement('div');
    tooltip.className = 'custom-tooltip';
    tooltip.textContent = text;
    tooltip.style.cssText = `
        position: absolute;
        background: rgba(13, 17, 23, 0.9);
        color: #F0F6FC;
        padding: 8px 12px;
        border-radius: 6px;
        font-size: 0.875rem;
        z-index: 1000;
        pointer-events: none;
        border: 1px solid #1DB954;
        backdrop-filter: blur(10px);
    `;
    
    document.body.appendChild(tooltip);
    
    const updatePosition = (e) => {
        tooltip.style.left = e.pageX + 10 + 'px';
        tooltip.style.top = e.pageY - 40 + 'px';
    };
    
    updatePosition(event);
    element.addEventListener('mousemove', updatePosition);
    
    element._tooltip = tooltip;
    element._updatePosition = updatePosition;
}

function hideTooltip(event) {
    const element = event.currentTarget;
    
    if (element._tooltip) {
        element._tooltip.remove();
        element.removeEventListener('mousemove', element._updatePosition);
        delete element._tooltip;
        delete element._updatePosition;
    }
}

// Add pulse animation styles
const style = document.createElement('style');
style.textContent = `
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    .custom-tooltip {
        animation: fadeIn 0.2s ease;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(5px); }
        to { opacity: 1; transform: translateY(0); }
    }
`;
document.head.appendChild(style);

// Data refresh functionality
function refreshDashboardData() {
    // This could be used to refresh data without page reload
    const sessionId = window.sessionStorage.getItem('session_id');
    if (!sessionId) return;
    
    // Would make an API call here if needed
    console.log('Dashboard data refresh requested');
}

// Export dashboard functionality
window.DashboardUtils = {
    initializeDashboard,
    refreshDashboardData,
    animateCounters,
    animateProgressBars
};

// Initialize dashboard when the function is called from template
window.initializeDashboard = initializeDashboard;

// Delete data function
function deleteData() {
    if (confirm('Are you sure you want to delete all your uploaded data? This action cannot be undone.')) {
        fetch('/delete-data', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert('Your data has been deleted successfully.');
                window.location.href = '/';
            } else {
                alert('Error deleting data: ' + data.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while deleting your data.');
        });
    }
}

// Auto-initialize if data is already available
document.addEventListener('DOMContentLoaded', function() {
    if (window.dashboardData) {
        initializeDashboard(window.dashboardData);
    }
});


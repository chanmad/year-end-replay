// Chart.js configuration and utilities for Year-End Replay

// Chart default configuration
Chart.defaults.font.family = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif";
Chart.defaults.color = '#8B949E';
Chart.defaults.borderColor = '#30363D';

// Color schemes for different chart types
const colorSchemes = {
    primary: {
        background: 'rgba(29, 185, 84, 0.2)',
        border: '#1DB954',
        gradient: ['#1DB954', '#1ed760']
    },
    secondary: {
        background: 'rgba(255, 107, 107, 0.2)',
        border: '#FF6B6B',
        gradient: ['#FF6B6B', '#4ECDC4']
    },
    tertiary: {
        background: 'rgba(102, 126, 234, 0.2)',
        border: '#667eea',
        gradient: ['#667eea', '#764ba2']
    },
    multiColor: [
        '#1DB954', '#FF6B6B', '#4ECDC4', '#667eea', '#764ba2',
        '#FFA726', '#26C6DA', '#AB47BC', '#66BB6A', '#EF5350'
    ]
};

// Utility function to create gradient
function createGradient(ctx, area, colors) {
    const gradient = ctx.createLinearGradient(0, area.bottom, 0, area.top);
    gradient.addColorStop(0, colors[0]);
    gradient.addColorStop(1, colors[1]);
    return gradient;
}

// Monthly activity chart configuration
function createMonthlyChart(canvasId, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    // Process monthly data
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    
    const processedData = months.map((month, index) => {
        const monthKey = `2024-${String(index + 1).padStart(2, '0')}`;
        return data[monthKey] || 0;
    });

    const maxValue = Math.max(...processedData);

    return new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: [{
                label: 'Activity',
                data: processedData,
                borderColor: colorSchemes.primary.border,
                backgroundColor: function(context) {
                    const chart = context.chart;
                    const {ctx, chartArea} = chart;
                    if (!chartArea) return null;
                    return createGradient(ctx, chartArea, colorSchemes.primary.gradient);
                },
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: colorSchemes.primary.border,
                pointBorderColor: '#ffffff',
                pointBorderWidth: 2,
                pointRadius: 6,
                pointHoverRadius: 8,
                pointHoverBackgroundColor: colorSchemes.primary.border,
                pointHoverBorderColor: '#ffffff',
                pointHoverBorderWidth: 3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                intersect: false,
                mode: 'index'
            },
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(13, 17, 23, 0.9)',
                    titleColor: '#F0F6FC',
                    bodyColor: '#F0F6FC',
                    borderColor: colorSchemes.primary.border,
                    borderWidth: 1,
                    cornerRadius: 8,
                    padding: 12,
                    displayColors: false,
                    callbacks: {
                        title: function(context) {
                            return `${context[0].label} 2024`;
                        },
                        label: function(context) {
                            const value = context.parsed.y;
                            const dataType = window.dashboardData?.dataType;
                            if (dataType === 'youtube') {
                                return `${value} videos watched`;
                            } else {
                                return `${value} reviews written`;
                            }
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        color: '#30363D',
                        drawBorder: false
                    },
                    ticks: {
                        color: '#8B949E',
                        font: {
                            size: 12,
                            weight: '500'
                        }
                    }
                },
                y: {
                    grid: {
                        color: '#30363D',
                        drawBorder: false
                    },
                    ticks: {
                        color: '#8B949E',
                        font: {
                            size: 12,
                            weight: '500'
                        },
                        beginAtZero: true,
                        max: Math.ceil(maxValue * 1.1)
                    }
                }
            },
            elements: {
                point: {
                    hoverRadius: 8
                }
            },
            animation: {
                duration: 2000,
                easing: 'easeOutQuart'
            }
        }
    });
}

// Top channels/items chart (horizontal bar chart)
function createTopItemsChart(canvasId, data, dataType) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    let labels, values, chartLabel;
    
    if (dataType === 'youtube') {
        // Top channels data
        const entries = Object.entries(data).slice(0, 5);
        labels = entries.map(([channel]) => 
            channel.length > 20 ? channel.substring(0, 20) + '...' : channel
        );
        values = entries.map(([, count]) => count);
        chartLabel = 'Videos Watched';
    } else {
        // Rating distribution data
        labels = ['1★', '2★', '3★', '4★', '5★'];
        values = labels.map((_, index) => data[index + 1] || 0);
        chartLabel = 'Number of Reviews';
    }

    return new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: colorSchemes.multiColor.slice(0, labels.length),
                borderColor: '#161B22',
                borderWidth: 2,
                hoverBorderWidth: 3,
                hoverBorderColor: '#F0F6FC'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#8B949E',
                        font: {
                            size: 11,
                            weight: '500'
                        },
                        padding: 15,
                        usePointStyle: true,
                        pointStyle: 'circle'
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(13, 17, 23, 0.9)',
                    titleColor: '#F0F6FC',
                    bodyColor: '#F0F6FC',
                    borderColor: colorSchemes.primary.border,
                    borderWidth: 1,
                    cornerRadius: 8,
                    padding: 12,
                    callbacks: {
                        label: function(context) {
                            const label = context.label;
                            const value = context.parsed;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            
                            if (dataType === 'youtube') {
                                return `${label}: ${value} videos (${percentage}%)`;
                            } else {
                                return `${label}: ${value} reviews (${percentage}%)`;
                            }
                        }
                    }
                }
            },
            cutout: '60%',
            animation: {
                duration: 2000,
                easing: 'easeOutQuart'
            }
        }
    });
}

// Trending chart for insights (small sparkline)
function createSparklineChart(canvasId, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    return new Chart(ctx, {
        type: 'line',
        data: {
            labels: Object.keys(data),
            datasets: [{
                data: Object.values(data),
                borderColor: colorSchemes.secondary.border,
                backgroundColor: colorSchemes.secondary.background,
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 0,
                pointHoverRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    enabled: false
                }
            },
            scales: {
                x: {
                    display: false
                },
                y: {
                    display: false
                }
            },
            elements: {
                point: {
                    radius: 0
                }
            },
            animation: {
                duration: 1500,
                easing: 'easeOutQuart'
            }
        }
    });
}

// Chart animation utilities
function animateChart(chart, delay = 0) {
    if (!chart) return;
    
    setTimeout(() => {
        chart.update('active');
    }, delay);
}

function animateCountUp(element, target, duration = 2000) {
    let start = 0;
    const range = target - start;
    const startTime = performance.now();
    
    function step(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        // Easing function (ease out cubic)
        const easeProgress = 1 - Math.pow(1 - progress, 3);
        
        const current = Math.floor(start + (range * easeProgress));
        element.textContent = current.toLocaleString();
        
        if (progress < 1) {
            requestAnimationFrame(step);
        } else {
            element.textContent = target.toLocaleString();
        }
    }
    
    requestAnimationFrame(step);
}

// Chart responsiveness utilities
function handleChartResize() {
    Chart.instances.forEach(chart => {
        chart.resize();
    });
}

// Initialize chart resize listener
window.addEventListener('resize', handleChartResize);

// Export chart creation functions
window.ChartUtils = {
    createMonthlyChart,
    createTopItemsChart,
    createSparklineChart,
    animateChart,
    animateCountUp,
    colorSchemes
};


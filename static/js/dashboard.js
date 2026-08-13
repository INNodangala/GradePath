/**
 * GradePath Dashboard JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    // Flash message close buttons
    const flashCloseButtons = document.querySelectorAll('.flash-close');
    flashCloseButtons.forEach(button => {
        button.addEventListener('click', function() {
            this.parentElement.remove();
        });
    });

    // Initialize charts if data is available
    initializeCharts();
});

function initializeCharts() {
    // Subject marks chart
    const subjectCtx = document.getElementById('subjectChart');
    if (subjectCtx && typeof subjectData !== 'undefined') {
        new Chart(subjectCtx, {
            type: 'bar',
            data: {
                labels: subjectData.labels,
                datasets: [{
                    label: 'Marks',
                    data: subjectData.values,
                    backgroundColor: 'rgba(99, 102, 241, 0.8)',
                    borderColor: 'rgba(99, 102, 241, 1)',
                    borderWidth: 1,
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    },
                    x: {
                        ticks: {
                            maxRotation: 45,
                            minRotation: 45
                        }
                    }
                }
            }
        });
    }

    // APS history chart
    const apsCtx = document.getElementById('apsChart');
    if (apsCtx && typeof apsData !== 'undefined' && apsData.labels.length > 0) {
        new Chart(apsCtx, {
            type: 'line',
            data: {
                labels: apsData.labels,
                datasets: [{
                    label: 'APS',
                    data: apsData.values,
                    fill: false,
                    borderColor: 'rgba(99, 102, 241, 1)',
                    backgroundColor: 'rgba(99, 102, 241, 1)',
                    tension: 0.1,
                    pointRadius: 4,
                    pointHoverRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        suggestedMax: 49
                    }
                }
            }
        });
    }
}

// Utility function to format percentage
function formatPercentage(value) {
    return Math.round(value) + '%';
}

// Animate match bars on scroll
function animateMatchBars() {
    const matchFills = document.querySelectorAll('.match-fill');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.width = entry.target.dataset.width || entry.target.style.width;
            }
        });
    }, { threshold: 0.5 });

    matchFills.forEach(fill => {
        observer.observe(fill);
    });
}

// Initialize animations
document.addEventListener('DOMContentLoaded', animateMatchBars);

/**
 * Telangana Engineering College Review System - Chart.js Engine
 */

function renderSentimentPieChart(canvasId, posPercent, neuPercent, negPercent) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: ['Positive 😊', 'Neutral 😐', 'Negative 😞'],
            datasets: [{
                data: [posPercent, neuPercent, negPercent],
                backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
                borderWidth: 2,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        font: { family: 'Plus Jakarta Sans', weight: '600' }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            return ` ${context.label}: ${context.raw}%`;
                        }
                    }
                }
            },
            cutout: '70%'
        }
    });
}

function renderModelComparisonChart(canvasId, modelData) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    const labels = Object.keys(modelData);
    const accuracies = labels.map(m => modelData[m].accuracy * 100);
    const f1Scores = labels.map(m => modelData[m].f1_score * 100);

    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Accuracy (%)',
                    data: accuracies,
                    backgroundColor: '#3b82f6',
                    borderRadius: 6
                },
                {
                    label: 'F1 Score (%)',
                    data: f1Scores,
                    backgroundColor: '#10b981',
                    borderRadius: 6
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: value => value + '%'
                    }
                }
            },
            plugins: {
                legend: { position: 'top' }
            }
        }
    });
}

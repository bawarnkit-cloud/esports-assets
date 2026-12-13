/* player_radar.js — Radar chart for player stats (Chart.js) */
(function () {
    var el = document.getElementById('playerRadarData');
    if (!el) return;
    var payload = JSON.parse(el.textContent);

    var ctx = document.getElementById('playerRadar');
    if (!ctx) return;

    new Chart(ctx, {
        type: 'radar',
        data: {
            labels: payload.labels,
            datasets: [{
                data: payload.data,
                backgroundColor: 'rgba(29,185,84,0.15)',
                borderColor: '#1db954',
                borderWidth: 2,
                pointBackgroundColor: '#1db954',
                pointRadius: 4
            }]
        },
        options: {
            responsive: true,
            scales: {
                r: {
                    min: 0, max: 100,
                    ticks: { display: false, stepSize: 20 },
                    grid: { color: 'rgba(255,255,255,0.08)' },
                    angleLines: { color: 'rgba(255,255,255,0.08)' },
                    pointLabels: {
                        color: 'rgba(255,255,255,0.7)',
                        font: { size: 12, weight: '600' }
                    }
                }
            },
            plugins: { legend: { display: false } }
        }
    });
})();

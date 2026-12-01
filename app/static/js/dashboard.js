Chart.defaults.color = '#94a3b8';
Chart.defaults.font.family = 'Inter, sans-serif';

async function loadChartData() {
    const ctx1 = document.getElementById('lineChart').getContext('2d');
    const gradient1 = ctx1.createLinearGradient(0, 0, 0, 280);
    gradient1.addColorStop(0, 'rgba(34, 211, 238, 0.35)');
    gradient1.addColorStop(1, 'rgba(34, 211, 238, 0)');

    let labels = [], values = [];
    try {
        const res = await fetch('/api/history_chart');
        const data = await res.json();
        labels = data.labels;
        values = data.values;
    } catch (error) { console.error(error); }

    if (labels.length === 0) { labels = ["No Data"]; values = [0]; }

    new Chart(ctx1, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Consumption (kW)', data: values, borderColor: '#22d3ee',
                backgroundColor: gradient1, borderWidth: 2, fill: true, tension: 0.4,
                pointRadius: 4, pointBackgroundColor: '#22d3ee'
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { color: 'rgba(255,255,255,0.04)' } },
                y: { grid: { color: 'rgba(255,255,255,0.04)' } }
            }
        }
    });
}
loadChartData();

const citySelector = document.getElementById('citySelector');
if (citySelector) {
    citySelector.addEventListener('change', async function() {
        const selectedCity = this.value;
        try {
            const response = await fetch('/api/weather?city=' + selectedCity);
            const data = await response.json();
            document.getElementById('weatherTemp').innerHTML = data.temp + '°<span class="unit">C</span>';
            document.getElementById('weatherDesc').textContent = data.description;
            document.getElementById('weatherHumidity').textContent = '💧 ' + data.humidity + '%';
            document.getElementById('weatherWind').textContent = '💨 ' + data.wind_speed + ' m/s';
        } catch (error) { console.error(error); }
    });
}
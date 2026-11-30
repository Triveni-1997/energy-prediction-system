// ---- Chart.js global defaults ----
Chart.defaults.color = '#94a3b8';
Chart.defaults.font.family = 'Inter, sans-serif';
Chart.defaults.font.size = 12;

let lineChart;

// ---- Load 24h consumption line chart ----
async function loadChartData() {
    const ctx1 = document.getElementById('lineChart').getContext('2d');
    const gradient1 = ctx1.createLinearGradient(0, 0, 0, 280);
    gradient1.addColorStop(0, 'rgba(34, 211, 238, 0.35)');
    gradient1.addColorStop(1, 'rgba(34, 211, 238, 0)');

    // Fetch real data from Flask database
    let labels = [];
    let values = [];
    
    try {
        const res = await fetch('/api/history_chart');
        const data = await res.json();
        labels = data.labels;
        values = data.values;
    } catch (error) {
        console.error("Could not load chart data", error);
    }

    // If database is empty, show a placeholder
    if (labels.length === 0) {
        labels = ["No Data"];
        values = [0];
    }

    lineChart = new Chart(ctx1, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Predicted Consumption (kW)',
                data: values,
                borderColor: '#22d3ee',
                backgroundColor: gradient1,
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointBackgroundColor: '#22d3ee',
                pointHoverRadius: 6,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: { duration: 1000, easing: 'easeOutQuart' },
            interaction: { intersect: false, mode: 'index' },
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(15, 21, 35, 0.95)',
                    borderColor: 'rgba(34, 211, 238, 0.4)',
                    borderWidth: 1,
                    padding: 12,
                    displayColors: false,
                }
            },
            scales: {
                x: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { maxTicksLimit: 8 } },
                y: { grid: { color: 'rgba(255,255,255,0.04)' }, beginAtZero: false }
            }
        }
    });
}

// Initialize chart when page loads
loadChartData();


// ---- Handle Prediction Form Submission (For Dashboard Page) ----
const predForm = document.getElementById('predictionForm');
if (predForm) {
    predForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const submitBtn = this.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;
        
        submitBtn.innerHTML = '⏳ Predicting...';
        submitBtn.disabled = true;

        try {
            const formData = new FormData(this);
            const response = await fetch('/api/predict', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (response.ok) {
                alert('✅ Prediction successful: ' + data.prediction + ' kW');
                window.location.reload(); // Refresh page to update charts and metrics
            } else {
                alert('❌ Error: ' + (data.error || 'Failed to predict'));
            }
        } catch (error) {
            alert('❌ Network Error: Could not reach the server.');
        } finally {
            submitBtn.innerHTML = originalText;
            submitBtn.disabled = false;
        }
    });
}
// ---- Handle City Dropdown Change ----
const citySelector = document.getElementById('citySelector');
if (citySelector) {
    citySelector.addEventListener('change', async function() {
        const selectedCity = this.value;
        
        try {
            // Fetch new weather data from Flask API
            const response = await fetch(`/api/weather?city=${selectedCity}`);
            const data = await response.json();
            
            // Update the HTML elements with the new data
            document.getElementById('weatherTemp').innerHTML = `${data.temp}°<span class="unit">C</span>`;
            document.getElementById('weatherDesc').textContent = data.description;
            document.getElementById('weatherHumidity').textContent = `💧 ${data.humidity}%`;
            document.getElementById('weatherWind').textContent = `💨 ${data.wind_speed} m/s`;
            
        } catch (error) {
            console.error("Error fetching weather:", error);
        }
    });
}
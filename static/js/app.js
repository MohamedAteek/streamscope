// ── StreamScope frontend ──────────────────────────────────────────────
// Connects via WebSocket, updates machine cards, live charts, alert feed.

const WS_URL    = `ws://${location.host}/ws/stream`;
const MACHINES  = ["machine_a", "machine_b", "machine_c"];
const COLORS    = { machine_a: "#3b82f6", machine_b: "#a855f7", machine_c: "#22c55e" };
const MAX_POINTS = 60;

// Per-machine chart data buffers
const chartData = {};
MACHINES.forEach(m => { chartData[m] = { labels: [], values: [] }; });

// Stats accumulators
const stats = {};
MACHINES.forEach(m => { stats[m] = { count: 0, sum: 0, min: Infinity, max: -Infinity, anomalies: 0 }; });

// Throughput counter
let eventsThisSecond = 0;
let throughput = 0;
setInterval(() => {
  throughput = eventsThisSecond;
  eventsThisSecond = 0;
  document.getElementById("throughput").textContent = `${throughput} events/s`;
}, 1000);


// ── Chart setup ──────────────────────────────────────────────────────
const charts = {};

function initCharts() {
  MACHINES.forEach(machineId => {
    const ctx = document.getElementById(`chart-${machineId}`).getContext("2d");
    charts[machineId] = new Chart(ctx, {
      type: "line",
      data: {
        labels: [],
        datasets: [{
          data: [],
          borderColor: COLORS[machineId],
          borderWidth: 1.5,
          pointRadius: 0,
          tension: 0.3,
          fill: true,
          backgroundColor: COLORS[machineId] + "18",
        }]
      },
      options: {
        animation: false,
        responsive: true,
        maintainAspectRatio: true,
        aspectRatio: 2.4,
        plugins: { legend: { display: false }, tooltip: { enabled: false } },
        scales: {
          x: { display: false },
          y: {
            grid: { color: "#2e3348" },
            ticks: { color: "#8892a4", font: { size: 10 }, maxTicksLimit: 4 },
          }
        }
      }
    });
  });
}


// ── WebSocket ─────────────────────────────────────────────────────────
function connect() {
  const ws = new WebSocket(WS_URL);
  const dot = document.getElementById("conn-dot");
  const label = document.getElementById("conn-label");

  ws.onopen = () => {
    dot.classList.add("live");
    label.textContent = "Live";
  };

  ws.onmessage = (e) => {
    const event = JSON.parse(e.data);
    eventsThisSecond++;
    updateCard(event);
    updateChart(event);
    updateStats(event);
    if (event.severity !== "normal" || event.is_anomaly) {
      prependAlert(event);
    }
  };

  ws.onclose = () => {
    dot.classList.remove("live");
    label.textContent = "Reconnecting…";
    setTimeout(connect, 2000);
  };

  ws.onerror = () => ws.close();
}


// ── Card updates ──────────────────────────────────────────────────────
function updateCard(event) {
  const id = event.machine_id;
  const card = document.getElementById(`card-${id}`);
  if (!card) return;

  card.querySelector(".value").textContent = event.value.toFixed(2);
  card.querySelector(".unit").textContent  = event.unit || "";

  const badge = card.querySelector(".badge");
  badge.className = `badge ${event.severity}`;
  badge.textContent = event.is_anomaly
    ? `⚠ ${event.severity}`
    : event.severity;

  card.className = `machine-card ${event.severity === "normal" ? "" : event.severity}`;
}


// ── Chart updates ─────────────────────────────────────────────────────
function updateChart(event) {
  const id = event.machine_id;
  const chart = charts[id];
  const data  = chart.data;
  const ts    = new Date(event.timestamp).toLocaleTimeString();

  data.labels.push(ts);
  data.datasets[0].data.push(event.value);

  if (data.labels.length > MAX_POINTS) {
    data.labels.shift();
    data.datasets[0].data.shift();
  }

  chart.update("none");
}


// ── Stats updates ─────────────────────────────────────────────────────
function updateStats(event) {
  const id = event.machine_id;
  const s  = stats[id];

  s.count++;
  s.sum += event.value;
  if (event.value < s.min) s.min = event.value;
  if (event.value > s.max) s.max = event.value;
  if (event.is_anomaly) s.anomalies++;

  const avg = s.count > 0 ? (s.sum / s.count).toFixed(2) : "—";

  const row = document.getElementById(`stats-${id}`);
  if (!row) return;
  row.cells[1].textContent = avg;
  row.cells[2].textContent = s.min === Infinity  ? "—" : s.min.toFixed(2);
  row.cells[3].textContent = s.max === -Infinity ? "—" : s.max.toFixed(2);
  row.cells[4].textContent = s.anomalies;
}


// ── Alert feed ────────────────────────────────────────────────────────
function prependAlert(event) {
  const feed = document.getElementById("alert-feed");

  // Remove placeholder
  const placeholder = feed.querySelector(".no-alerts");
  if (placeholder) placeholder.remove();

  const time = new Date(event.timestamp).toLocaleTimeString();
  const machine = event.machine_id.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
  const label = event.is_anomaly ? "Anomaly detected" : event.severity;

  const item = document.createElement("div");
  item.className = `alert-item ${event.severity}`;
  item.innerHTML = `
    <strong>${machine}</strong> — ${event.sensor_type} = <strong>${event.value.toFixed(2)}${event.unit}</strong>
    &nbsp;<span class="badge ${event.severity}">${label}</span>
    <div class="alert-time">${time} &nbsp;·&nbsp; z-score: ${event.zscore}</div>
  `;

  feed.insertBefore(item, feed.firstChild);

  // Cap at 50 alerts shown
  while (feed.children.length > 50) feed.removeChild(feed.lastChild);
}


// ── Boot ──────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  initCharts();
  connect();
});
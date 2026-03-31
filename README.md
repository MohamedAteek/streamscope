# StreamScope
Real-Time Industrial Sensor Analytics Platform

## Overview
StreamScope is a real-time streaming analytics application that simulates 
industrial IoT sensor data, processes it live, detects anomalies, and 
visualizes everything on a live dashboard. Sensor readings stream 
continuously from multiple machines, and the system flags faults and 
anomalies the moment they occur.

## How It Works

1. **Generate** — sensor_generator.py simulates multiple industrial 
   machines sending temperature, pressure, vibration, and humidity 
   readings to the API every second
2. **Ingest** — FastAPI receives each reading, validates it, and stores 
   it in an in-memory ring buffer per machine per sensor
3. **Detect** — anomaly detection runs on every incoming reading, 
   flagging values that exceed thresholds or deviate from rolling averages
4. **Visualize** — the dashboard polls the API and updates charts and 
   alerts in real time

## Tech Stack
- **Backend** — Python 3.11, FastAPI, Uvicorn
- **Streaming** — httpx, threading, in-memory ring buffers
- **Analytics** — NumPy, pandas, rolling statistics
- **Frontend** — Jinja2, Vanilla JS, Chart.js

## Installation
```bash
git clone https://github.com/MohamedAteek/streamscope.git
cd streamscope
pyenv local 3.11.9
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Start the server:
```bash
python app.py
```

In a separate terminal start the sensor generator:
```bash
python sensor_generator.py
```

Open `http://localhost:8000`

## Windows Note
If you encounter UnicodeEncodeError in the terminal, this is a Windows 
console encoding issue with special characters. The fix is to replace 
Unicode characters in log messages with ASCII equivalents:
```python
# Instead of
f"[{status}] {machine_id} · {sensor_type} = {value} → HTTP {resp.status_code}"

# Use
f"[{status}] {machine_id} - {sensor_type} = {value} -> HTTP {resp.status_code}"
```

## Project Structure
```
src/
  core/         config, logging, constants
  routes/       ingest, stream, dashboard endpoints
  services/     buffer, anomaly detection, stats
  utils/        validators, response handler
static/         css, js
templates/      index.html
logs/           app logs
sensor_generator.py   simulates industrial IoT machines
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/api/ingest` | Receive sensor reading |
| GET | `/api/stream/{machine_id}` | Latest readings per machine |
| GET | `/api/anomalies` | Recent anomaly flags |
| GET | `/api/stats` | Aggregate statistics |

Docs at `http://localhost:8000/docs`

## Data Storage
Sensor data is stored in memory using ring buffers — no database 
required. Each machine maintains a fixed-size buffer per sensor type. 
On server restart all data resets. To persist data to disk, modify 
the buffer service to write to CSV or JSON on each ingest.

Logs are written to `logs/streamscope.log` where you can trace every 
sensor reading and server event.

## Fault Injection
The sensor generator periodically injects fault readings — values 
deliberately outside normal operating ranges. These trigger the anomaly 
detection system and appear on the dashboard as alerts. Fault injection 
rate and severity are configurable in sensor_generator.py.

## Anomaly Detection
Every incoming reading is checked against two conditions — static 
thresholds defined per sensor type in constants.py, and a rolling 
Z-score calculated from the last N readings in the buffer. Either 
condition triggering produces an anomaly flag with timestamp, machine 
ID, sensor type, value, and severity.


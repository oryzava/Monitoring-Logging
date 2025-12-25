from flask import Flask, request, jsonify, Response
import requests
import time
import psutil
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# ===== REQUEST METRICS (4 metrik) =====
REQUEST_COUNT = Counter(
    'http_requests_total', 
    'Total HTTP Requests', 
    ['method', 'endpoint']
)
REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds', 
    'HTTP Request Latency'
)
THROUGHPUT = Counter(
    'http_requests_throughput', 
    'Requests per second'
)
ERROR_COUNT = Counter(
    'http_request_errors_total', 
    'Total HTTP Errors', 
    ['error_type']
)

# ===== SYSTEM METRICS (4 metrik) =====
CPU_USAGE = Gauge('system_cpu_usage', 'CPU Usage Percentage')
RAM_USAGE = Gauge('system_ram_usage', 'RAM Usage Percentage')
DISK_USAGE = Gauge('system_disk_usage', 'Disk Usage Percentage')
NETWORK_SENT = Counter('network_bytes_sent', 'Total Network Bytes Sent')

# ===== MODEL METRICS (2 metrik) =====
PREDICTION_COUNT = Counter('model_predictions_total', 'Total Predictions Made')
PREDICTION_TIME = Histogram('model_prediction_duration_seconds', 'Model Prediction Time')

@app.route('/metrics', methods=['GET'])
def metrics():
    """Endpoint untuk Prometheus scraping"""
    # Update metrik sistem
    CPU_USAGE.set(psutil.cpu_percent(interval=1))
    RAM_USAGE.set(psutil.virtual_memory().percent)
    DISK_USAGE.set(psutil.disk_usage('/').percent)
    
    # Network stats
    net_io = psutil.net_io_counters()
    NETWORK_SENT.inc(net_io.bytes_sent)
    
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

@app.route('/predict', methods=['POST'])
def predict():
    """Endpoint untuk prediksi heart disease"""
    start_time = time.time()
    
    # Tracking request
    REQUEST_COUNT.labels(method='POST', endpoint='/predict').inc()
    THROUGHPUT.inc()
    
    # URL MLflow model serving (via Docker)
    api_url = "http://127.0.0.1:5001/invocations"
    data = request.get_json()

    try:
        # Kirim request ke MLflow model
        model_start = time.time()
        response = requests.post(api_url, json=data, timeout=10)
        model_duration = time.time() - model_start
        
        # Model metrics
        PREDICTION_COUNT.inc()
        PREDICTION_TIME.observe(model_duration)
        
        # Request metrics
        duration = time.time() - start_time
        REQUEST_LATENCY.observe(duration)
        
        return jsonify(response.json()), response.status_code
    
    except requests.exceptions.Timeout:
        ERROR_COUNT.labels(error_type='Timeout').inc()
        return jsonify({"error": "Request timeout"}), 504
    
    except requests.exceptions.ConnectionError:
        ERROR_COUNT.labels(error_type='ConnectionError').inc()
        return jsonify({"error": "Cannot connect to MLflow model"}), 503
    
    except Exception as e:
        ERROR_COUNT.labels(error_type=type(e).__name__).inc()
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000, debug=False)
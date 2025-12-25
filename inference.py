import requests
import json
import time

# Data heart disease sample
data = {
    "dataframe_split": {
        "columns": ["sex", "cp", "fbs", "restecg", "thalch", "exang", "slope", "pca_1", "pca_2", "pca_3", "pca_4"],
        "data": [
            [1, 2, 0, 0, 122.0, 1, 1, 0.10627555835593, -0.2693485156672243, 0.2780845314312962, -0.1146266715092153],
            [1, 2, 0, 1, 118.57489001774502, 0, 1, 0.4277593774385935, -0.29554717425377, -0.0662915021406352, -0.1172605358149821],
            [1, 0, 0, 1, 122.0, 1, 1, -0.0179620500287476, 0.063313921845154, -0.0650013670118478, 0.1308171072969362]
        ]
    }
}

print("Sending 50 requests to generate metrics...\n")

# Kirim 50 request untuk generate data
for i in range(50):
    try:
        response = requests.post("http://127.0.0.1:8000/predict", json=data)
        print(f"✅ Request {i+1}/50 - Status: {response.status_code}")
        time.sleep(0.3)  # Delay 0.3 detik
    except Exception as e:
        print(f"❌ Error on request {i+1}: {e}")

print("\n🎉 Done! Now refresh Prometheus UI to see the metrics.")
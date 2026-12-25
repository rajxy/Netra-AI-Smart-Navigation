import base64
import os
import threading

import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request
from ultralytics import YOLO

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024

_model = None
_model_lock = threading.Lock()
MODEL_PATH = os.environ.get("NETRA_MODEL", "yolov8n.pt")
CONFIDENCE = float(os.environ.get("CONFIDENCE_THRESHOLD", "0.45"))
SAFE_DISTANCE = float(os.environ.get("SAFE_DISTANCE_METERS", "1.8"))
FOCAL_LENGTH = float(os.environ.get("FOCAL_LENGTH_PIXELS", "600"))
KNOWN_WIDTH = float(os.environ.get("KNOWN_OBJECT_WIDTH_METERS", "0.5"))


def get_model():
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                _model = YOLO(MODEL_PATH)
    return _model


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "Netra AI", "model_loaded": _model is not None})


@app.post("/api/detect")
def detect():
    if "frame" not in request.files:
        return jsonify({"error": "No camera frame was received."}), 400

    raw = request.files["frame"].read()
    if not raw:
        return jsonify({"error": "The uploaded camera frame is empty."}), 400

    image = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return jsonify({"error": "Could not decode the camera frame."}), 400

    height, width = image.shape[:2]
    # Bound inference cost on small free-tier instances.
    if width > 640:
        scale = 640 / width
        image = cv2.resize(image, (640, int(height * scale)))
        height, width = image.shape[:2]

    try:
        model = get_model()
        result = model.predict(image, conf=CONFIDENCE, imgsz=416, verbose=False)[0]
    except Exception as exc:
        app.logger.exception("Model inference failed")
        return jsonify({"error": "AI model could not run on this free server. Please retry shortly.",
                        "detail": str(exc)[:240]}), 503

    detections = []
    for box in result.boxes:
        x1, y1, x2, y2 = [float(v) for v in box.xyxy[0].tolist()]
        cls_id = int(box.cls[0])
        label = str(model.names.get(cls_id, "object"))
        confidence = float(box.conf[0])
        box_width = max(1.0, x2 - x1)
        distance = round((KNOWN_WIDTH * FOCAL_LENGTH) / box_width, 2)
        center_x = (x1 + x2) / 2
        zone = "Left" if center_x < width / 3 else ("Center" if center_x < 2 * width / 3 else "Right")
        detections.append({
            "label": label, "confidence": round(confidence, 3),
            "bbox": [round(x1), round(y1), round(x2), round(y2)],
            "zone": zone, "distance_m": distance,
            "warning": distance < SAFE_DISTANCE
        })

    detections.sort(key=lambda item: item["distance_m"])
    alerts = [
        f"Warning. {item['label']} on your {item['zone']}, approximately {item['distance_m']} metres."
        for item in detections if item["warning"]
    ]
    return jsonify({"width": width, "height": height, "detections": detections,
                    "alerts": alerts, "safe_distance_m": SAFE_DISTANCE})


@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "Frame is too large. Reduce camera resolution and try again."}), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))

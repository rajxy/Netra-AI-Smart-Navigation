# Netra AI – Smart Navigation System for Visually Impaired

**Netra AI** is an AI-powered assistive navigation prototype designed to support people with visual impairments by identifying objects in a live camera feed, estimating their approximate distance, locating them in the user's field of view, and providing spoken warnings.

## Live Demo

**Try Netra AI:** https://netra-ai-web.onrender.com/

The web application runs in a browser. Allow camera permission to start the live detection experience.

> **Safety notice:** Netra AI is an experimental prototype. Object detection and camera-based distance estimates can be inaccurate or delayed. It must not be used as a replacement for a white cane, guide dog, trained mobility support, or other established safety practices. Always use appropriate mobility aids and exercise independent judgement.

## Features

- **Live camera input:** Uses the browser's camera after the user grants permission.
- **Real-time object detection:** Uses the YOLOv8 model to identify common objects.
- **Approximate distance estimation:** Estimates proximity from the detected bounding-box width and configurable camera assumptions.
- **Spatial awareness:** Classifies detected objects as **Left**, **Center**, or **Right**.
- **Voice alerts:** Uses browser speech synthesis to announce nearby detected objects.
- **Responsive interface:** Designed to work on desktop and mobile browsers.
- **Health endpoint:** Provides a simple endpoint for deployment health checks.

## Technology Stack

| Area | Technologies |
|---|---|
| Programming language | Python |
| Web framework | Flask |
| Object detection | Ultralytics YOLOv8 |
| Computer vision | OpenCV |
| Numerical processing | NumPy |
| Model runtime | PyTorch (CPU build) |
| Production server | Gunicorn |
| Frontend | HTML, CSS, JavaScript |
| Hosting | Render |

## How It Works

1. The user opens the web application and grants camera access.
2. The browser captures a camera frame and sends it to the Flask detection endpoint.
3. The YOLOv8 model identifies objects in the frame.
4. Netra AI estimates approximate distance and assigns each detection to a left, center, or right zone.
5. If an object is within the configured warning threshold, the browser can announce a spoken alert.
6. The interface displays detected objects, zones, and estimated distances.

## Run Locally

### Prerequisites

- Python 3.11 recommended
- Git
- A webcam or camera-enabled device
- Internet access on the first run so the YOLO model weights can be downloaded if they are not already available

### Installation

Clone the repository:

```bash
git clone https://github.com/rajxy/Netra-AI-Smart-Navigation.git
cd Netra-AI-Smart-Navigation
```

Create and activate a virtual environment:

**Windows (PowerShell):**

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the web application:

```bash
python app.py
```

Open **http://127.0.0.1:10000** in your browser and allow camera access.

For a production-style local run:

```bash
gunicorn --workers 1 --threads 2 --timeout 120 --bind 0.0.0.0:10000 app:app
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serves the Netra AI web interface |
| GET | `/health` | Returns service health and whether the model is loaded |
| POST | `/api/detect` | Accepts an uploaded image frame and returns object detections, zones, estimated distances, and warning messages |

The `/api/detect` endpoint expects a multipart form upload with the image under the field name `frame`.

## Configuration

The web application supports the following optional environment variables:

| Variable | Default | Description |
|---|---:|---|
| `NETRA_MODEL` | `yolov8n.pt` | YOLO model weights path or model identifier |
| `CONFIDENCE_THRESHOLD` | `0.45` | Minimum confidence for detections |
| `SAFE_DISTANCE_METERS` | `1.8` | Distance below which a warning is generated |
| `FOCAL_LENGTH_PIXELS` | `600` | Approximate camera focal length used by the distance calculation |
| `KNOWN_OBJECT_WIDTH_METERS` | `0.5` | Assumed real-world object width used by the distance calculation |
| `PORT` | `10000` | Port used by the local Flask server; Render supplies this automatically |

**Distance-estimation note:** The current distance calculation uses a simplified assumed object width and focal length. It is not calibrated for every camera, object class, or environment and should be treated as an approximate demonstration, not a dependable safety measurement.

## Deployment on Render

This repository is configured for a Render Python Web Service.

- **Build command:** `pip install --no-cache-dir -r requirements.txt`
- **Start command:** `gunicorn --workers 1 --threads 2 --timeout 120 --bind 0.0.0.0:$PORT app:app`
- **Health check path:** `/health`
- **Python version:** Defined in `.python-version`

The deployed service uses the free instance plan. Free instances may sleep after inactivity, so the first request after a period of inactivity can take longer. CPU and memory are limited; model startup and inference performance may vary.

## Project Structure

```text
Netra-AI-Smart-Navigation/
├── app.py                  # Flask web application and detection API
├── templates/
│   └── index.html          # Web interface and browser camera/voice logic
├── src/
│   ├── object_detector.py  # YOLO object detection module
│   ├── navigation_engine.py# Left/center/right hazard classification
│   └── src/
│       └── distance_estimator.py
├── main.py                 # Original application entry point
├── requirements.txt        # Python dependencies
├── .python-version         # Python runtime version
└── README.md
```

## Future Improvements

- Calibrate distance estimation separately for supported cameras and object classes.
- Improve obstacle prioritization and alert timing.
- Evaluate inference speed and memory use on low-resource devices.
- Add accessibility testing with users and mobility specialists.
- Expand testing across lighting, indoor, and outdoor environments.

## Disclaimer

This project is developed for learning, demonstration, and research purposes. It is not a certified medical device or safety system. The developers do not guarantee detection accuracy, distance accuracy, or uninterrupted operation. Do not rely on this prototype as the sole means of avoiding obstacles.

## Author

**Repository:** https://github.com/rajxy/Netra-AI-Smart-Navigation  
**Live application:** https://netra-ai-web.onrender.com/
